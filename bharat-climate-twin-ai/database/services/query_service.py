import pandas as pd
import logging
import math
from typing import Optional
from database.connector import PostgreSQLConnector

# Logger setup
logger = logging.getLogger("climate_data_pipeline")


def calculate_haversine_distance(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    """
    Calculates the great-circle distance between two points on the Earth's surface 
    in kilometers using the Haversine formula.
    """
    # Convert decimal degrees to radians
    lon1_rad, lat1_rad, lon2_rad, lat2_rad = map(math.radians, [lon1, lat1, lon2, lat2])
    
    # Differences
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad
    
    # Formula
    a = math.sin(dlat / 2.0)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2.0)**2
    c = 2.0 * math.asin(math.sqrt(a))
    r = 6371.0  # Earth radius in kilometers
    return c * r


class ClimateGridQueryService:
    """
    Geospatial and temporal climate query service using optimized PostGIS operations.
    If PostGIS is not available on the PostgreSQL host, it automatically falls back 
    to standard SQL index-assisted queries combined with Haversine distance filtering.
    """

    def __init__(self, connector: PostgreSQLConnector = None):
        self.connector = connector or PostgreSQLConnector()
        self.has_postgis = self._check_postgis_support()

    def _check_postgis_support(self) -> bool:
        """
        Queries the database extensions registry to check if PostGIS is enabled.
        """
        try:
            with self.connector.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'postgis');")
                    return cursor.fetchone()[0]
        except Exception:
            return False

    def _execute_query_to_df(self, query: str, params: tuple) -> pd.DataFrame:
        """
        Executes a database query and returns the output directly in a Pandas DataFrame.
        """
        try:
            with self.connector.get_connection() as conn:
                df = pd.read_sql_query(query, conn, params=params)
            return df
        except Exception as e:
            logger.error(f"Database query execution failed: {str(e)}")
            raise e

    def get_by_grid_id(self, grid_id: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Queries chronological observations for a specific grid cell location.
        """
        logger.info(f"Querying grid cell {grid_id} between {start_date} and {end_date}")
        query = """
            SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                   temperature_range, risk_score, geom_wkt
            FROM public.climate_grid
            WHERE grid_id = %s AND date BETWEEN %s AND %s
            ORDER BY date ASC;
        """
        return self._execute_query_to_df(query, (grid_id, start_date, end_date))

    def get_by_date(self, date: str) -> pd.DataFrame:
        """
        Queries spatial state snapshots for all mapped grid cells on a specific day.
        """
        logger.info(f"Querying all grid cell snapshots for date: {date}")
        query = """
            SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                   temperature_range, risk_score, geom_wkt
            FROM public.climate_grid
            WHERE date = %s
            ORDER BY grid_id ASC;
        """
        return self._execute_query_to_df(query, (date,))

    def get_within_radius(self, lat: float, lon: float, radius_km: float, date: Optional[str] = None) -> pd.DataFrame:
        """
        Performs Point-Proximity radius search.
        - Uses PostGIS ST_DWithin with geography type if available.
        - Uses Haversine distance computations in Python on standard bounding box selections otherwise.
        """
        logger.info(f"Querying records within {radius_km} km of POINT({lon} {lat}) (PostGIS active: {self.has_postgis})")
        radius_meters = radius_km * 1000.0

        if self.has_postgis:
            if date:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE ST_DWithin(geom::geography, ST_MakePoint(%s, %s)::geography, %s)
                      AND date = %s
                    ORDER BY date DESC, grid_id ASC;
                """
                return self._execute_query_to_df(query, (lon, lat, radius_meters, date))
            else:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE ST_DWithin(geom::geography, ST_MakePoint(%s, %s)::geography, %s)
                    ORDER BY date DESC, grid_id ASC;
                """
                return self._execute_query_to_df(query, (lon, lat, radius_meters))
        else:
            # Fallback: Estimate bounding box offsets
            # 1 degree lat ~ 111.12 km
            # 1 degree lon ~ 111.12 * cos(lat) km
            lat_offset = radius_km / 111.12
            cos_lat = math.cos(math.radians(lat))
            lon_offset = radius_km / (111.12 * cos_lat) if cos_lat > 1e-4 else radius_km / 111.12
            
            min_lat = lat - lat_offset
            max_lat = lat + lat_offset
            min_lon = lon - lon_offset
            max_lon = lon + lon_offset

            logger.info(f"Standard SQL Fallback: Querying bbox: Lat [{min_lat:.4f}, {max_lat:.4f}], Lon [{min_lon:.4f}, {max_lon:.4f}]")
            
            # Fetch candidates using indexed BBOX query
            df_candidates = self.get_within_bbox(min_lat, max_lat, min_lon, max_lon, date=date)
            if df_candidates.empty:
                return df_candidates

            # Compute Haversine distance in Python and filter
            distances = df_candidates.apply(
                lambda row: calculate_haversine_distance(lon, lat, row["longitude"], row["latitude"]), axis=1
            )
            df_in_radius = df_candidates[distances <= radius_km].copy()
            logger.info(f"Haversine filter matched {len(df_in_radius)} of {len(df_candidates)} candidates.")
            
            return df_in_radius.sort_values(by=["date", "grid_id"], ascending=[False, True]).reset_index(drop=True)

    def get_within_bbox(self, min_lat: float, max_lat: float, min_lon: float, max_lon: float, date: Optional[str] = None) -> pd.DataFrame:
        """
        Performs Bounding Box spatial search.
        - Uses PostGIS ST_MakeEnvelope if available.
        - Uses standard comparative SQL check otherwise.
        """
        logger.info(f"Querying records within BBOX: Lat [{min_lat}, {max_lat}] | Lon [{min_lon}, {max_lon}] (PostGIS active: {self.has_postgis})")

        if self.has_postgis:
            if date:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE geom && ST_MakeEnvelope(%s, %s, %s, %s, 4326)
                      AND date = %s
                    ORDER BY grid_id ASC;
                """
                return self._execute_query_to_df(query, (min_lon, min_lat, max_lon, max_lat, date))
            else:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE geom && ST_MakeEnvelope(%s, %s, %s, %s, 4326)
                    ORDER BY date DESC, grid_id ASC;
                """
                return self._execute_query_to_df(query, (min_lon, min_lat, max_lon, max_lat))
        else:
            if date:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE latitude BETWEEN %s AND %s 
                      AND longitude BETWEEN %s AND %s
                      AND date = %s
                    ORDER BY grid_id ASC;
                """
                return self._execute_query_to_df(query, (min_lat, max_lat, min_lon, max_lon, date))
            else:
                query = """
                    SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                           temperature_range, risk_score, geom_wkt
                    FROM public.climate_grid
                    WHERE latitude BETWEEN %s AND %s 
                      AND longitude BETWEEN %s AND %s
                    ORDER BY date DESC, grid_id ASC;
                """
                return self._execute_query_to_df(query, (min_lat, max_lat, min_lon, max_lon))

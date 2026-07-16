import pandas as pd
import logging
import psycopg2.extras
from typing import Tuple
from database.connector import PostgreSQLConnector

# Logger setup
logger = logging.getLogger("climate_data_pipeline")


class ClimateGridInsertionService:
    """
    High-performance data ingestion service for PostgreSQL/PostGIS.
    Supports bulk transactions and SQL Upserts (ON CONFLICT DO UPDATE).
    Detects PostGIS support dynamically to choose between spatial geom and text fallbacks.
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
                    res = cursor.fetchone()[0]
                    logger.info(f"PostGIS support detected: {res}")
                    return res
        except Exception as e:
            logger.warning(f"Failed to query database for PostGIS support: {str(e)}. Defaulting to Standard SQL fallback.")
            return False

    def insert_grid_records(self, df: pd.DataFrame) -> int:
        """
        Validates, formats, and executes bulk upsert of gridded records into target climate_grid table.
        Uses geometry WKT to populate PostGIS geom column if available.
        """
        logger.info(f"Preparing to ingest {len(df)} records into climate_grid table")

        if df.empty:
            logger.warning("Empty DataFrame passed to insertion service. Skipping ingestion.")
            return 0

        df_copy = df.copy()

        # 1. Coordinate grids verification and ID mapping if missing
        if "grid_id" not in df_copy.columns:
            logger.info("Auto-generating missing grid identifiers based on coordinate centroids")
            def get_grid_id(row):
                lat = round(row["latitude"] / 0.25) * 0.25
                lon = round(row["longitude"] / 0.25) * 0.25
                return f"IN_TN_G_{int(round(lat * 100))}_{int(round(lon * 100))}"
            df_copy["grid_id"] = df_copy.apply(get_grid_id, axis=1)

        # 2. Daily temperature range recalculation
        if "temperature_range" not in df_copy.columns:
            df_copy["temperature_range"] = df_copy["max_temperature"] - df_copy["min_temperature"]

        # 3. Dynamic compound risk score computation if missing
        if "risk_score" not in df_copy.columns:
            logger.info("Computing environmental climate risk scores")
            anomaly = df_copy.get("climate_anomaly_score", 0.0)
            heatwave = df_copy.get("heatwave_indicator", 0)
            drought = df_copy.get("drought_indicator", 0)
            df_copy["risk_score"] = anomaly + (2.0 * heatwave) + (3.0 * drought)

        # 4. Ingestion loop depending on PostGIS availability
        if self.has_postgis:
            query = """
            INSERT INTO public.climate_grid (
                grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                temperature_range, risk_score, geom_wkt, geom
            ) VALUES %s
            ON CONFLICT (grid_id, date) 
            DO UPDATE SET
                rainfall = EXCLUDED.rainfall,
                max_temperature = EXCLUDED.max_temperature,
                min_temperature = EXCLUDED.min_temperature,
                temperature_range = EXCLUDED.temperature_range,
                risk_score = EXCLUDED.risk_score,
                geom_wkt = EXCLUDED.geom_wkt,
                geom = EXCLUDED.geom;
            """
            
            records_to_insert = []
            for _, row in df_copy.iterrows():
                lon, lat = float(row["longitude"]), float(row["latitude"])
                geom_wkt = f"SRID=4326;POINT({lon:.4f} {lat:.4f})"
                
                records_to_insert.append((
                    str(row["grid_id"]),
                    str(row["date"]),
                    float(row["latitude"]),
                    float(row["longitude"]),
                    float(row["rainfall"]) if pd.notnull(row["rainfall"]) else None,
                    float(row["max_temperature"]) if pd.notnull(row["max_temperature"]) else None,
                    float(row["min_temperature"]) if pd.notnull(row["min_temperature"]) else None,
                    float(row["temperature_range"]) if pd.notnull(row["temperature_range"]) else None,
                    float(row["risk_score"]) if pd.notnull(row["risk_score"]) else 0.0,
                    geom_wkt,
                    geom_wkt # Will be converted via template ST_GeomFromEWKT
                ))

            template = "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, ST_GeomFromEWKT(%s))"

        else:
            query = """
            INSERT INTO public.climate_grid (
                grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                temperature_range, risk_score, geom_wkt
            ) VALUES %s
            ON CONFLICT (grid_id, date) 
            DO UPDATE SET
                rainfall = EXCLUDED.rainfall,
                max_temperature = EXCLUDED.max_temperature,
                min_temperature = EXCLUDED.min_temperature,
                temperature_range = EXCLUDED.temperature_range,
                risk_score = EXCLUDED.risk_score,
                geom_wkt = EXCLUDED.geom_wkt;
            """
            
            records_to_insert = []
            for _, row in df_copy.iterrows():
                lon, lat = float(row["longitude"]), float(row["latitude"])
                geom_wkt = f"SRID=4326;POINT({lon:.4f} {lat:.4f})"
                
                records_to_insert.append((
                    str(row["grid_id"]),
                    str(row["date"]),
                    float(row["latitude"]),
                    float(row["longitude"]),
                    float(row["rainfall"]) if pd.notnull(row["rainfall"]) else None,
                    float(row["max_temperature"]) if pd.notnull(row["max_temperature"]) else None,
                    float(row["min_temperature"]) if pd.notnull(row["min_temperature"]) else None,
                    float(row["temperature_range"]) if pd.notnull(row["temperature_range"]) else None,
                    float(row["risk_score"]) if pd.notnull(row["risk_score"]) else 0.0,
                    geom_wkt
                ))
            
            template = None  # Uses default %s positioning

        # 5. Bulk SQL Upsert Transaction Execution
        try:
            with self.connector.get_cursor() as cursor:
                psycopg2.extras.execute_values(cursor, query, records_to_insert, template=template)
            
            inserted_count = len(records_to_insert)
            logger.info(f"Ingested {inserted_count} climate records successfully (UPSERT).")
            return inserted_count
            
        except Exception as e:
            logger.error(f"Bulk data ingestion failed: {str(e)}")
            raise e

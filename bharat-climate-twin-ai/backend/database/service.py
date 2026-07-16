import logging
from typing import List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database.models import ClimateGrid, SpatialRegions

db_logger = logging.getLogger("climate_database")

class ClimateQueryService:
    """
    Climate Query Service Layer using PostGIS spatial functionalities.
    Provides nearby search, bounding boxes, district spatial masks, and multi-parameter filters.
    """

    def __init__(self, db: Session):
        self.db = db

    def search_nearby_grids(
        self, lat: float, lon: float, radius_km: float, date: Optional[Any] = None
    ) -> List[ClimateGrid]:
        """
        Queries all grid cell observations within a specific radius (in km) from a point.
        """
        try:
            point_wkt = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
            # ST_DistanceSphere returns distance in meters
            query = self.db.query(ClimateGrid).filter(
                func.ST_DistanceSphere(ClimateGrid.geom, point_wkt) <= radius_km * 1000.0
            )
            if date:
                query = query.filter(ClimateGrid.observation_date == date)
            return query.order_by(ClimateGrid.observation_date.desc()).all()
        except Exception as e:
            db_logger.error(f"Error in search_nearby_grids (lat: {lat}, lon: {lon}, radius: {radius_km}km): {str(e)}")
            raise e

    def search_bbox_grids(
        self, min_lat: float, max_lat: float, min_lon: float, max_lon: float, date: Optional[Any] = None
    ) -> List[ClimateGrid]:
        """
        Queries all grid cell observations falling inside a bounding box.
        """
        try:
            # ST_MakeEnvelope(xmin, ymin, xmax, ymax, srid)
            bbox_geom = func.ST_MakeEnvelope(min_lon, min_lat, max_lon, max_lat, 4326)
            query = self.db.query(ClimateGrid).filter(
                func.ST_Contains(bbox_geom, ClimateGrid.geom)
            )
            if date:
                query = query.filter(ClimateGrid.observation_date == date)
            return query.order_by(ClimateGrid.observation_date.desc()).all()
        except Exception as e:
            db_logger.error(f"Error in search_bbox_grids (Lat: [{min_lat}, {max_lat}], Lon: [{min_lon}, {max_lon}]): {str(e)}")
            raise e

    def search_district_grids(self, district_name: str, date: Optional[Any] = None) -> List[ClimateGrid]:
        """
        Queries all grid cell observations located inside an administrative district.
        """
        try:
            query = self.db.query(ClimateGrid).join(
                SpatialRegions,
                func.ST_Contains(SpatialRegions.bounding_box, ClimateGrid.geom)
            ).filter(SpatialRegions.district == district_name)
            if date:
                query = query.filter(ClimateGrid.observation_date == date)
            return query.order_by(ClimateGrid.observation_date.desc()).all()
        except Exception as e:
            db_logger.error(f"Error in search_district_grids for '{district_name}': {str(e)}")
            raise e

    def search_date_grids(self, date: Any) -> List[ClimateGrid]:
        """
        Queries all grid cell observations for a specific date.
        """
        try:
            return self.db.query(ClimateGrid).filter(
                ClimateGrid.observation_date == date
            ).all()
        except Exception as e:
            db_logger.error(f"Error in search_date_grids for '{date}': {str(e)}")
            raise e

    def filter_climate_data(
        self,
        min_rain: Optional[float] = None,
        max_rain: Optional[float] = None,
        min_temp: Optional[float] = None,
        max_temp: Optional[float] = None,
        date: Optional[Any] = None
    ) -> List[ClimateGrid]:
        """
        Advanced filtering by rainfall, temperature, and/or date.
        """
        try:
            query = self.db.query(ClimateGrid)
            if date:
                query = query.filter(ClimateGrid.observation_date == date)
            if min_rain is not None:
                query = query.filter(ClimateGrid.rainfall >= min_rain)
            if max_rain is not None:
                query = query.filter(ClimateGrid.rainfall <= max_rain)
            if min_temp is not None:
                query = query.filter(ClimateGrid.min_temperature >= min_temp)
            if max_temp is not None:
                query = query.filter(ClimateGrid.max_temperature <= max_temp)
            return query.all()
        except Exception as e:
            db_logger.error(f"Error in filter_climate_data: {str(e)}")
            raise e


class INSATIntegrationService:
    """
    Geospatial integration engine base class supporting future INSAT-3D/3DR gridded datasets
    for merging with existing ground-based IMD grids.
    """
    
    def __init__(self, db: Session):
        self.db = db

    def align_satellite_grids(self, insat_df: Any) -> bool:
        db_logger.info("Initializing INSAT satellite grids spatial coordinate alignment placeholder.")
        # Future implementation will perform spatial intersection matches using ST_Distance/ST_Contains
        return True

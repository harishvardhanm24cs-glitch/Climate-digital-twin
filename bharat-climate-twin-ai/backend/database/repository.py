import logging
from typing import List, Tuple, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database.models import ClimateGrid, SpatialRegions

db_logger = logging.getLogger("climate_database")

class ClimateGridRepository:
    """
    Climate Repository Layer that isolates database operations from business logic.
    Handles standard query retrieval for grid cells, region queries, temporal, and spatial states.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_all_grids(self) -> List[Tuple[str, float, float]]:
        """
        Retrieves all unique grid cells with coordinates.
        Returns:
            List of tuples: (grid_id, latitude, longitude)
        """
        try:
            return self.db.query(
                ClimateGrid.grid_id, ClimateGrid.latitude, ClimateGrid.longitude
            ).distinct().all()
        except Exception as e:
            db_logger.error(f"Error in get_all_grids: {str(e)}")
            raise e

    def get_grid_by_id(self, grid_id: str) -> List[ClimateGrid]:
        """
        Retrieves all daily observations for a specific grid_id, ordered chronologically.
        """
        try:
            return self.db.query(ClimateGrid).filter(
                ClimateGrid.grid_id == grid_id
            ).order_by(ClimateGrid.observation_date).all()
        except Exception as e:
            db_logger.error(f"Error in get_grid_by_id for '{grid_id}': {str(e)}")
            raise e

    def get_grid_by_location(self, lat: float, lon: float) -> List[ClimateGrid]:
        """
        Retrieves all daily observations for a coordinate pair (latitude, longitude).
        """
        try:
            return self.db.query(ClimateGrid).filter(
                ClimateGrid.latitude == lat, ClimateGrid.longitude == lon
            ).order_by(ClimateGrid.observation_date).all()
        except Exception as e:
            db_logger.error(f"Error in get_grid_by_location at ({lat}, {lon}): {str(e)}")
            raise e

    def get_latest_state(self) -> List[ClimateGrid]:
        """
        Retrieves all grid cell observations for the latest available date.
        """
        try:
            max_date = self.db.query(func.max(ClimateGrid.observation_date)).scalar()
            if not max_date:
                return []
            return self.get_state_by_date(max_date)
        except Exception as e:
            db_logger.error(f"Error in get_latest_state: {str(e)}")
            raise e

    def get_state_by_date(self, date: Any) -> List[ClimateGrid]:
        """
        Retrieves all grid cell observations for a specific date.
        """
        try:
            return self.db.query(ClimateGrid).filter(
                ClimateGrid.observation_date == date
            ).all()
        except Exception as e:
            db_logger.error(f"Error in get_state_by_date for '{date}': {str(e)}")
            raise e

    def get_region(self, region_name: str) -> List[ClimateGrid]:
        """
        Retrieves all observations for a administrative region (district or state) 
        using PostGIS spatial intersection.
        """
        try:
            # Join ClimateGrid and SpatialRegions where grid coordinate point falls within region boundary
            return self.db.query(ClimateGrid).join(
                SpatialRegions,
                func.ST_Contains(SpatialRegions.bounding_box, ClimateGrid.geom)
            ).filter(
                (SpatialRegions.district == region_name) | (SpatialRegions.state == region_name)
            ).all()
        except Exception as e:
            db_logger.error(f"Error in get_region for '{region_name}': {str(e)}")
            raise e

    def get_rainfall(self, grid_id: str, start_date: Any, end_date: Any) -> List[Tuple[Any, float]]:
        """
        Retrieves daily rainfall values for a grid cell over a specific date range.
        Returns:
            List of tuples: (observation_date, rainfall)
        """
        try:
            return self.db.query(
                ClimateGrid.observation_date, ClimateGrid.rainfall
            ).filter(
                ClimateGrid.grid_id == grid_id,
                ClimateGrid.observation_date.between(start_date, end_date)
            ).order_by(ClimateGrid.observation_date).all()
        except Exception as e:
            db_logger.error(f"Error in get_rainfall for grid '{grid_id}': {str(e)}")
            raise e

    def get_temperature(self, grid_id: str, start_date: Any, end_date: Any) -> List[Tuple[Any, float, float]]:
        """
        Retrieves daily max and min temperatures for a grid cell over a specific date range.
        Returns:
            List of tuples: (observation_date, max_temperature, min_temperature)
        """
        try:
            return self.db.query(
                ClimateGrid.observation_date, ClimateGrid.max_temperature, ClimateGrid.min_temperature
            ).filter(
                ClimateGrid.grid_id == grid_id,
                ClimateGrid.observation_date.between(start_date, end_date)
            ).order_by(ClimateGrid.observation_date).all()
        except Exception as e:
            db_logger.error(f"Error in get_temperature for grid '{grid_id}': {str(e)}")
            raise e

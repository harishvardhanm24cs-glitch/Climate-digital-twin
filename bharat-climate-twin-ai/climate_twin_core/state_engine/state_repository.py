import datetime
import logging
from typing import List, Optional, Dict, Tuple
from sqlalchemy.orm import Session
from backend.database.models import ClimateGrid, SpatialRegions
from climate_twin_core.state_engine.state_snapshot import StateSnapshot

logger = logging.getLogger("climate_database")

class StateRepository:
    """
    Decoupled database repository for the Digital Twin State Engine.
    Interacts with public/climate tables solely using SQLAlchemy ORM abstractions.
    """
    def __init__(self, db: Session):
        self.db = db

    def get_latest_state(self, date_val: datetime.date) -> List[StateSnapshot]:
        """
        Retrieves all grid cell observations for a specific date from PostgreSQL.
        Maps the ORM model objects to StateSnapshot instances.
        """
        try:
            records = self.db.query(ClimateGrid).filter(
                ClimateGrid.observation_date == date_val
            ).all()
            
            snapshots = []
            for rec in records:
                # Convert date to datetime at midnight for timestamp representation
                ts = datetime.datetime.combine(rec.observation_date, datetime.time.min)
                snap = StateSnapshot(
                    grid_id=rec.grid_id,
                    timestamp=ts,
                    rainfall=rec.rainfall,
                    max_temperature=rec.max_temperature,
                    min_temperature=rec.min_temperature,
                    risk_score=rec.risk_score if rec.risk_score is not None else 0.0,
                    last_updated=rec.updated_at,
                    version=1 # Initial DB read starts at version 1
                )
                snapshots.append(snap)
            return snapshots
        except Exception as e:
            logger.error(f"StateRepository get_latest_state failed: {str(e)}")
            raise RuntimeError(f"Database query failed in StateRepository: {str(e)}") from e

    def get_historical_state(
        self, grid_id: str, start_date: datetime.date, end_date: datetime.date
    ) -> List[StateSnapshot]:
        """
        Retrieves time-series observations for a specific grid_id in date ranges.
        """
        try:
            records = self.db.query(ClimateGrid).filter(
                ClimateGrid.grid_id == grid_id,
                ClimateGrid.observation_date.between(start_date, end_date)
            ).order_by(ClimateGrid.observation_date.asc()).all()
            
            snapshots = []
            for rec in records:
                ts = datetime.datetime.combine(rec.observation_date, datetime.time.min)
                snap = StateSnapshot(
                    grid_id=rec.grid_id,
                    timestamp=ts,
                    rainfall=rec.rainfall,
                    max_temperature=rec.max_temperature,
                    min_temperature=rec.min_temperature,
                    risk_score=rec.risk_score if rec.risk_score is not None else 0.0,
                    last_updated=rec.updated_at,
                    version=1
                )
                snapshots.append(snap)
            return snapshots
        except Exception as e:
            logger.error(f"StateRepository get_historical_state failed: {str(e)}")
            raise RuntimeError(f"Database query failed in StateRepository: {str(e)}") from e

    def save_state(
        self,
        snapshot: StateSnapshot,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> bool:
        """
        Saves or updates a StateSnapshot in the PostgreSQL database using ORM.
        If the record doesn't exist, it creates one. If it does, it updates the meteorological fields.
        """
        try:
            obs_date = snapshot.timestamp.date()
            record = self.db.query(ClimateGrid).filter(
                ClimateGrid.grid_id == snapshot.grid_id,
                ClimateGrid.observation_date == obs_date
            ).first()

            if record:
                # Update existing record
                record.rainfall = snapshot.rainfall
                record.max_temperature = snapshot.max_temperature
                record.min_temperature = snapshot.min_temperature
                record.risk_score = snapshot.risk_score
                # updated_at will auto-update
            else:
                # Insert new record. Find latitude/longitude from other records if not provided.
                lat = latitude
                lon = longitude
                if lat is None or lon is None:
                    existing_coords = self.db.query(
                        ClimateGrid.latitude, ClimateGrid.longitude
                    ).filter(
                        ClimateGrid.grid_id == snapshot.grid_id
                    ).first()
                    if existing_coords:
                        lat, lon = existing_coords.latitude, existing_coords.longitude
                    else:
                        # Fallback coordinates if none found in db
                        lat, lon = 0.0, 0.0
                        logger.warning(
                            f"No coordinates found for grid_id '{snapshot.grid_id}'. "
                            f"Defaulting to (0.0, 0.0)."
                        )

                geom_str = f"SRID=4326;POINT({lon} {lat})"
                record = ClimateGrid(
                    grid_id=snapshot.grid_id,
                    observation_date=obs_date,
                    latitude=lat,
                    longitude=lon,
                    rainfall=snapshot.rainfall,
                    max_temperature=snapshot.max_temperature,
                    min_temperature=snapshot.min_temperature,
                    risk_score=snapshot.risk_score,
                    geom=geom_str
                )
                self.db.add(record)

            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"StateRepository save_state failed for grid '{snapshot.grid_id}': {str(e)}")
            raise RuntimeError(f"Database save failed in StateRepository: {str(e)}") from e

    def delete_state(self, grid_id: str, date_val: datetime.date) -> bool:
        """
        Deletes a ClimateGrid record for a specific grid_id and observation date.
        """
        try:
            record = self.db.query(ClimateGrid).filter(
                ClimateGrid.grid_id == grid_id,
                ClimateGrid.observation_date == date_val
            ).first()

            if record:
                self.db.delete(record)
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"StateRepository delete_state failed for grid '{grid_id}' on {date_val}: {str(e)}")
            raise RuntimeError(f"Database delete failed in StateRepository: {str(e)}") from e

    def get_grid_coordinates(self) -> Dict[str, Tuple[float, float, str]]:
        """
        Retrieves the geographical coordinates and WKT geometries for all unique grid cells.
        Returns:
            Dict: mapping grid_id to (latitude, longitude, geom_wkt)
        """
        try:
            from sqlalchemy import func
            # Query unique grid coordinates. Since geom WKT is needed, we cast geom to text
            records = self.db.query(
                ClimateGrid.grid_id,
                ClimateGrid.latitude,
                ClimateGrid.longitude,
                func.ST_AsText(ClimateGrid.geom).label("geom_wkt")
            ).distinct(ClimateGrid.grid_id).all()
            
            result = {}
            for rec in records:
                result[rec.grid_id] = (rec.latitude, rec.longitude, rec.geom_wkt)
            return result
        except Exception as e:
            logger.error(f"StateRepository get_grid_coordinates failed: {str(e)}")
            raise RuntimeError(f"Database query failed in StateRepository: {str(e)}") from e

    def get_spatial_regions(self) -> List[Dict[str, Any]]:
        """
        Retrieves all administrative regions with their WKT geometries.
        """
        try:
            from sqlalchemy import func
            records = self.db.query(
                SpatialRegions.district,
                SpatialRegions.state,
                SpatialRegions.grid_count,
                func.ST_AsText(SpatialRegions.bounding_box).label("geom_wkt")
            ).all()
            return [
                {
                    "district": r.district,
                    "state": r.state,
                    "grid_count": r.grid_count,
                    "geom_wkt": r.geom_wkt
                }
                for r in records
            ]
        except Exception as e:
            logger.error(f"StateRepository get_spatial_regions failed: {str(e)}")
            raise RuntimeError(f"Database query failed in StateRepository: {str(e)}") from e



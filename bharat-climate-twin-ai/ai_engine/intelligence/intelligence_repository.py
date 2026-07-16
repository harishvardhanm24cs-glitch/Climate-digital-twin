import datetime
import numpy as np
from typing import List, Dict, Any, Optional

from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from ai_engine.intelligence.intelligence_exceptions import RepositoryAccessError
from ai_engine.intelligence.intelligence_logger import get_intelligence_logger

logger = get_intelligence_logger("intelligence_repository")

class ClimateIntelligenceRepository:
    """
    Intelligence Repository Layer.
    Strictly encapsulates communication with the Digital Twin State Manager and Repository.
    NEVER communicates directly with underlying PostgreSQL/SQLite persistence engines.
    """
    def __init__(self, state_manager: StateManager, state_repo: StateRepository):
        self.state_manager = state_manager
        self.state_repo = state_repo

    def get_current_state(self) -> List[StateSnapshot]:
        """Exposes active observation state snapshots from Digital Twin Core."""
        try:
            snapshots = self.state_manager.get_current_state()
            logger.info(f"Retrieved {len(snapshots)} current state snapshot(s).")
            return snapshots
        except Exception as e:
            logger.error(f"Failed to fetch current state: {str(e)}")
            raise RepositoryAccessError(f"Error accessing current state: {str(e)}")

    def get_historical_state(self, grid_id: str, start_date: datetime.date, end_date: datetime.date) -> List[StateSnapshot]:
        """Queries historical observation timelines for a specific grid cell."""
        try:
            snapshots = self.state_repo.get_history(grid_id, start_date, end_date)
            logger.info(f"Retrieved {len(snapshots)} historical state snapshot(s) for grid {grid_id}.")
            return snapshots
        except Exception as e:
            logger.error(f"Failed to fetch historical state for {grid_id}: {str(e)}")
            raise RepositoryAccessError(f"Error accessing historical state: {str(e)}")

    def get_region_state(self, district_or_state: str) -> List[StateSnapshot]:
        """Filters active snapshots by regional district or state boundary."""
        try:
            all_snaps = self.get_current_state()
            region_snaps = [
                snap for snap in all_snaps
                if (hasattr(snap, "district") and snap.district == district_or_state) or
                   (hasattr(snap, "state_name") and snap.state_name == district_or_state) or
                   (district_or_state in snap.grid_id)
            ]
            logger.info(f"Retrieved {len(region_snaps)} regional snapshot(s) for {district_or_state}.")
            return region_snaps if region_snaps else all_snaps
        except Exception as e:
            logger.error(f"Failed to fetch regional state for {district_or_state}: {str(e)}")
            raise RepositoryAccessError(f"Error accessing regional state: {str(e)}")

    def get_grid_state(self, grid_id: str, target_date: Optional[datetime.date] = None) -> Optional[StateSnapshot]:
        """Retrieves exact state snapshot for a single grid cell."""
        try:
            if target_date is None:
                target_date = datetime.date.today()
            snapshot = self.state_repo.get_state(grid_id, target_date)
            if not snapshot:
                # Fallback to current memory manager state
                for s in self.state_manager.get_current_state():
                    if s.grid_id == grid_id:
                        return s
            return snapshot
        except Exception as e:
            logger.error(f"Failed to fetch grid state for {grid_id}: {str(e)}")
            raise RepositoryAccessError(f"Error accessing grid state: {str(e)}")

    def get_state_statistics(self) -> Dict[str, Any]:
        try:
            snapshots = self.get_current_state()
            if not snapshots:
                return {"grid_count": 0, "rainfall_mean": 0.0, "max_temp_mean": 0.0, "min_temp_mean": 0.0}

            rainfalls = [s.rainfall for s in snapshots if s.rainfall is not None]
            max_temps = [s.max_temperature for s in snapshots if s.max_temperature is not None]
            min_temps = [s.min_temperature for s in snapshots if s.min_temperature is not None]

            return {
                "grid_count": len(snapshots),
                "rainfall_mean": round(float(np.mean(rainfalls)), 2) if rainfalls else 0.0,
                "rainfall_max": round(float(np.max(rainfalls)), 2) if rainfalls else 0.0,
                "max_temp_mean": round(float(np.mean(max_temps)), 2) if max_temps else 0.0,
                "min_temp_mean": round(float(np.mean(min_temps)), 2) if min_temps else 0.0,
            }
        except Exception as e:
            logger.error(f"Failed to compute state statistics: {str(e)}")
            raise RepositoryAccessError(f"Error computing state statistics: {str(e)}")

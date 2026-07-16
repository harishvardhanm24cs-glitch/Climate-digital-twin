import os
import sys
import datetime
from typing import List, Optional, Dict, Any

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.grid_repository import GridRepository
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("query_engine")


class TwinQueryEngine:
    """
    Twin Query Engine (Module 2 – Phase 2.5).
    Acts as the exclusive mediator for retrieving state from the Digital Twin.
    Ensures downstream models (AI predictions, dashboards, simulations) never 
    query PostgreSQL directly.
    """

    def __init__(
        self,
        state_manager: StateManager,
        timeline_manager: TimelineManager,
        grid_repository: GridRepository
    ):
        self.state_manager = state_manager
        self.timeline_manager = timeline_manager
        self.grid_repository = grid_repository
        logger.info("Twin Query Engine mediator initialised.")

    def query_current_state(self) -> List[StateSnapshot]:
        """
        Retrieves the active climate state for all registered grid cells.
        """
        logger.info("Querying current digital twin state...")
        states = self.state_manager.get_current_state()
        logger.debug(f"Current state returned {len(states)} cells.")
        return states

    def query_historical_state(
        self,
        grid_id: str,
        start_date: datetime.date,
        end_date: datetime.date
    ) -> List[StateSnapshot]:
        """
        Retrieves historical climate records for a specific grid cell within a range.
        Uses TimelineManager checkpoint/delta traversal.
        """
        logger.info(f"Querying historical state for grid {grid_id} between {start_date} and {end_date}...")
        states = self.timeline_manager.historical_query(grid_id, start_date, end_date)
        logger.debug(f"Historical query returned {len(states)} snapshots.")
        return states

    def query_regional_state(
        self,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float
    ) -> List[StateSnapshot]:
        """
        Retrieves active states for all grid cells located within a bounding box.
        """
        logger.info(f"Querying regional state for bounds: lat:[{min_lat}, {max_lat}], lon:[{min_lon}, {max_lon}]...")
        matching_cells = self.grid_repository.get_by_region(min_lat, max_lat, min_lon, max_lon)
        matching_ids = {c.grid_id for c in matching_cells}
        
        all_states = self.state_manager.get_current_state()
        regional_states = [s for s in all_states if s.grid_id in matching_ids]
        logger.debug(f"Regional state query returned {len(regional_states)} active cells inside bounds.")
        return regional_states

    def query_grid_state(self, grid_id: str) -> Optional[StateSnapshot]:
        """
        Retrieves the active climate state of a single specific grid cell.
        """
        logger.info(f"Querying current state for grid ID: {grid_id}...")
        state = self.state_manager.active_states.get(grid_id)
        if state:
            logger.debug(f"Grid state found: {grid_id} (Temp: {state.max_temperature}°C)")
        else:
            logger.debug(f"Grid state NOT found: {grid_id}")
        return state


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Twin Query Engine Ready")


if __name__ == "__main__":
    run_standalone_demo()

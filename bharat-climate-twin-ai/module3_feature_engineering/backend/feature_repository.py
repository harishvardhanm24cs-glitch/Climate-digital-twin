from typing import List
from climate_twin_core.state_engine.query_engine import TwinQueryEngine
from climate_twin_core.state_engine.state_snapshot import StateSnapshot

class ClimateFeatureRepository:
    """
    Feature Repository mediator (Module 3 – Phase 3.2).
    Connects to the Module 2 TwinQueryEngine to read observation states.
    """

    def __init__(self, query_engine: TwinQueryEngine):
        self.query_engine = query_engine

    def get_current_states(self) -> List[StateSnapshot]:
        return self.query_engine.query_current_state()

    def get_historical_states(self, grid_id: str, start_date, end_date) -> List[StateSnapshot]:
        return self.query_engine.query_historical_state(grid_id, start_date, end_date)

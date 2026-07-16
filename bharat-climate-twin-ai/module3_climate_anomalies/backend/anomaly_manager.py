import os
import sys
import datetime
from unittest.mock import MagicMock

# Add parent path to PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.query_engine import TwinQueryEngine
from module3_climate_anomalies.backend.anomaly_engine import ClimateAnomalyEngine
from module3_climate_anomalies.backend.anomaly_logger import setup_anomaly_logger

logger = setup_anomaly_logger("anomaly_manager")


class ClimateAnomalyManager:
    """
    Climate Anomaly Manager (Module 3 – Phase 3.4).
    Orchestrates programmatic instantiations and executions of the ClimateAnomalyEngine.
    """

    def __init__(self):
        # 1. Setup Grid Cells
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.grid_repo.register(GridCell("TN_0825_7625", 8.25, 76.25, "POINT(76.25 8.25)", "Thanjavur"))
        self.grid_repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)", "Trichy"))
        self.grid_repo.register(GridCell("TN_1325_8025", 13.25, 80.25, "POINT(80.25 13.25)", "Chennai"))
        self.grid_repo.register(GridCell("TN_1350_8050", 13.5, 80.5, "POINT(80.5 13.5)", "Vellore"))

        # 2. Setup mock DB state repo and managers
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        # Seed state manager with baseline states
        ts = datetime.datetime.now(datetime.timezone.utc)
        self.baseline = [
            StateSnapshot("TN_0800_7600", ts, 21.4, 34.2, 25.0, 1.2, "CURRENT"),
            StateSnapshot("TN_0825_7625", ts, 5.5, 36.0, 24.0, 1.8, "WARNING"),
            StateSnapshot("TN_1100_7800", ts, 45.0, 38.5, 26.0, 2.8, "CRITICAL"),
            StateSnapshot("TN_1325_8025", ts, 0.0, 33.0, 22.5, 0.5, "CURRENT"),
            StateSnapshot("TN_1350_8050", ts, 12.0, 32.8, 23.5, 1.0, "CURRENT"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.baseline}
        
        self.timeline_manager = TimelineManager(self.state_manager, self.state_repo, "state_history/timeline")
        self.query_engine = TwinQueryEngine(self.state_manager, self.timeline_manager, self.grid_repo)
        
        self.anomaly_engine = ClimateAnomalyEngine(self.query_engine)
        logger.info("Initialized ClimateAnomalyManager v1.0.0")

    def run_pipeline(self):
        """Execute the anomalies computation pipeline."""
        logger.info("Executing Climate Anomaly pipeline...")
        return self.anomaly_engine.run_anomaly_pipeline()


if __name__ == "__main__":
    manager = ClimateAnomalyManager()
    manager.run_pipeline()

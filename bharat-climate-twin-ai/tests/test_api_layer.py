import os
import sys
import datetime
import unittest
from unittest.mock import MagicMock
from fastapi import HTTPException

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.routes.state_routes import (
    get_current_state,
    get_historical_timeline,
    get_grid_observations,
    run_sandbox_simulation,
    get_climate_events
)
from backend.schemas.api_schemas import SimulationRequest
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.spatial_engine import GeospatialTwinEngine
from climate_twin_core.state_engine.simulation_engine import ScenarioSimulationEngine
from climate_twin_core.state_engine.event_engine import ClimateEvent, ClimateEventEngine

class TestAPIRouteHandlersDirectly(unittest.TestCase):
    def setUp(self):
        # Mocks
        self.mock_db = MagicMock()
        self.mock_repo = MagicMock(spec=StateRepository)
        self.mock_manager = MagicMock(spec=StateManager)
        self.mock_timeline = MagicMock(spec=TimelineManager)
        self.mock_geo = MagicMock(spec=GeospatialTwinEngine)
        self.mock_sim = MagicMock(spec=ScenarioSimulationEngine)
        self.mock_event = MagicMock(spec=ClimateEventEngine)

        self.test_date = datetime.date(2026, 6, 25)
        self.test_datetime = datetime.datetime(2026, 6, 25, 12, 0, 0)

    def test_get_current_state_json_direct(self):
        """Verify get_current_state returns JSON serialized list of states."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        self.mock_manager.get_current_state.return_value = [snap]

        result = get_current_state(
            date=self.test_date,
            format="json",
            db=self.mock_db,
            manager=self.mock_manager,
            geo_engine=self.mock_geo
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].grid_id, "GRID_01")
        self.mock_manager.refresh_states.assert_called_once_with(self.test_date)

    def test_get_current_state_geojson_direct(self):
        """Verify get_current_state with format=geojson returns GeoJSON dict."""
        geojson_mock = {
            "type": "FeatureCollection",
            "features": []
        }
        self.mock_geo.generate_geojson.return_value = geojson_mock

        result = get_current_state(
            date=self.test_date,
            format="geojson",
            db=self.mock_db,
            manager=self.mock_manager,
            geo_engine=self.mock_geo
        )
        self.assertEqual(result["type"], "FeatureCollection")
        self.mock_geo.generate_geojson.assert_called_once_with(self.test_date)

    def test_get_historical_timeline_validation_direct(self):
        """Verify get_historical_timeline validates date bounds and throws HTTP 400."""
        # Start date after end date should raise HTTPException
        with self.assertRaises(HTTPException) as ctx:
            get_historical_timeline(
                grid_id="GRID_01",
                start_date=datetime.date(2026, 6, 10),
                end_date=datetime.date(2026, 6, 1),
                resolution="weekly",
                timeline_manager=self.mock_timeline
            )
        self.assertEqual(ctx.exception.status_code, 400)

    def test_get_historical_timeline_weekly_direct(self):
        """Verify get_historical_timeline fetches weekly aggregates."""
        agg_mock = [{"start_date": "2026-06-01", "total_rainfall": 25.0}]
        self.mock_timeline.get_aggregated_history.return_value = agg_mock

        result = get_historical_timeline(
            grid_id="GRID_01",
            start_date=datetime.date(2026, 6, 1),
            end_date=datetime.date(2026, 6, 10),
            resolution="weekly",
            timeline_manager=self.mock_timeline
        )
        self.assertEqual(result, agg_mock)
        self.mock_timeline.get_aggregated_history.assert_called_once_with(
            "GRID_01", datetime.date(2026, 6, 1), datetime.date(2026, 6, 10), "weekly"
        )

    def test_get_grid_observations_direct(self):
        """Verify get_grid_observations retrieves snapshots."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        self.mock_repo.get_historical_state.return_value = [snap]

        result = get_grid_observations(
            grid_id="GRID_01",
            start_date=datetime.date(2026, 6, 1),
            end_date=datetime.date(2026, 6, 30),
            repo=self.mock_repo
        )
        self.assertEqual(result, [snap])

    def test_run_sandbox_simulation_direct(self):
        """Verify run_sandbox_simulation triggers What-If simulation."""
        req = SimulationRequest(
            date=self.test_date,
            scenario_type="temperature_increase",
            parameter_value=2.0,
            name="SimRun"
        )
        sim_mock = {"simulation_id": "sim_uuid"}
        self.mock_sim.run_simulation.return_value = sim_mock

        result = run_sandbox_simulation(
            req=req,
            manager=self.mock_manager,
            sim_engine=self.mock_sim
        )
        self.assertEqual(result, sim_mock)
        self.mock_manager.refresh_states.assert_called_once_with(self.test_date)
        self.mock_sim.run_simulation.assert_called_once_with(
            self.test_date, "temperature_increase", 2.0, "SimRun"
        )

    def test_get_climate_events_with_date_direct(self):
        """Verify get_climate_events with date triggers detection."""
        event = ClimateEvent(
            event_id="evt_uuid",
            grid_id="GRID_01",
            event_type="heatwave",
            date_val=self.test_date,
            severity="WARNING",
            confidence=0.85,
            description="Hot",
            metrics={}
        )
        self.mock_event.detect_events.return_value = [event]

        result = get_climate_events(
            date=self.test_date,
            manager=self.mock_manager,
            event_engine=self.mock_event
        )
        self.assertEqual(result, [event])
        self.mock_event.detect_events.assert_called_once_with(self.test_date)
        self.mock_event.store_event_history.assert_called_once()

    def test_get_climate_events_history_direct(self):
        """Verify get_climate_events without date compiles event logs."""
        self.mock_event.get_event_history.return_value = [{"event_id": "evt_uuid"}]

        result = get_climate_events(
            date=None,
            manager=self.mock_manager,
            event_engine=self.mock_event
        )
        self.assertEqual(result, [{"event_id": "evt_uuid"}])
        self.mock_event.get_event_history.assert_called_once()

if __name__ == "__main__":
    unittest.main()

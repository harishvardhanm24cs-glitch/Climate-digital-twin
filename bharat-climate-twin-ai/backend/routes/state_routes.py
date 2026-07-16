import time
import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, Path, Response
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database.database import get_db
from backend.database.models import ClimateGrid
from backend.schemas.api_schemas import GridStateResponse, SimulationRequest, SimulationResponse, EventResponse

from climate_twin_core.state_engine import (
    StateSnapshot,
    StateRepository,
    StateManager,
    TimelineManager,
    GeospatialTwinEngine,
    ScenarioSimulationEngine,
    ClimateEventEngine,
    TwinHealthMonitor
)

router = APIRouter(tags=["State & Simulation Engine"])

# Dependency Injectors
def get_state_repo(db: Session = Depends(get_db)) -> StateRepository:
    return StateRepository(db)

def get_state_manager(repo: StateRepository = Depends(get_state_repo)) -> StateManager:
    return StateManager(repo)

def get_timeline_manager(
    manager: StateManager = Depends(get_state_manager),
    repo: StateRepository = Depends(get_state_repo)
) -> TimelineManager:
    return TimelineManager(manager, repo)

def get_geospatial_engine(
    manager: StateManager = Depends(get_state_manager),
    repo: StateRepository = Depends(get_state_repo)
) -> GeospatialTwinEngine:
    return GeospatialTwinEngine(manager, repo)

def get_simulation_engine(manager: StateManager = Depends(get_state_manager)) -> ScenarioSimulationEngine:
    return ScenarioSimulationEngine(manager)

def get_event_engine(manager: StateManager = Depends(get_state_manager)) -> ClimateEventEngine:
    return ClimateEventEngine(manager)

def get_health_monitor() -> TwinHealthMonitor:
    return TwinHealthMonitor()


@router.get(
    "/current",
    response_model=List[GridStateResponse],
    summary="Retrieve current climate states",
    description="Returns latest grid cell observations. Supports format=geojson query for Leaflet web maps."
)
def get_current_state(
    date: Optional[datetime.date] = Query(None, description="Target observation date (defaults to latest available date)"),
    format: str = Query("json", description="Response format structure (json, geojson)"),
    db: Session = Depends(get_db),
    manager: StateManager = Depends(get_state_manager),
    geo_engine: GeospatialTwinEngine = Depends(get_geospatial_engine)
):
    # Determine target date
    if date is None:
        try:
            db_max_date = db.query(func.max(ClimateGrid.observation_date)).scalar()
            target_date = db_max_date or datetime.date.today()
        except Exception:
            target_date = datetime.date.today()
    else:
        target_date = date

    # Refresh states
    t_start = time.perf_counter()
    try:
        manager.refresh_states(target_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to refresh states for {target_date}: {str(e)}")
    finally:
        duration_ms = (time.perf_counter() - t_start) * 1000
        TwinHealthMonitor.record_latency("state_refresh", duration_ms)

    if format == "geojson":
        # Returns raw GeoJSON dict (bypasses Pydantic list validation)
        t_start = time.perf_counter()
        try:
            return geo_engine.generate_geojson(target_date)
        finally:
            duration_ms = (time.perf_counter() - t_start) * 1000
            TwinHealthMonitor.record_latency("tile_rendering", duration_ms)
    else:
        return manager.get_current_state()


@router.get(
    "/history",
    response_model=List[Any],
    summary="Query historical timelines",
    description="Queries historical climate time-series observations for a grid cell with weekly/monthly aggregations."
)
def get_historical_timeline(
    grid_id: str = Query(..., description="Target grid cell identifier (e.g. TN_GRID_000001)"),
    start_date: datetime.date = Query(..., description="Start date of temporal window"),
    end_date: datetime.date = Query(..., description="End date of temporal window"),
    resolution: str = Query("daily", description="Aggregation resolution resolution (daily, weekly, monthly)"),
    timeline_manager: TimelineManager = Depends(get_timeline_manager)
):
    if not grid_id:
        raise HTTPException(status_code=400, detail="grid_id query parameter is required.")

    if start_date > end_date:
        raise HTTPException(status_code=400, detail="start_date must be less than or equal to end_date.")

    try:
        aggregated = timeline_manager.get_aggregated_history(grid_id, start_date, end_date, resolution)
        return aggregated
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compile historical timeline: {str(e)}")


@router.get(
    "/grid/{id}",
    response_model=List[GridStateResponse],
    summary="Query grid observations",
    description="Queries chronological raw daily snapshots for a single grid cell."
)
def get_grid_observations(
    grid_id: str = Path(..., alias="id", description="Unique grid cell ID (e.g. TN_GRID_000001)"),
    start_date: Optional[datetime.date] = Query(None, description="Optional window start date"),
    end_date: Optional[datetime.date] = Query(None, description="Optional window end date"),
    repo: StateRepository = Depends(get_state_repo)
):
    s_date = start_date or datetime.date(1900, 1, 1)
    e_date = end_date or datetime.date(2100, 1, 1)

    try:
        records = repo.get_historical_state(grid_id, s_date, e_date)
        return records
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve grid history: {str(e)}")


@router.post(
    "/simulate",
    response_model=SimulationResponse,
    summary="Run What-If scenario simulations",
    description="Executes a rule-based What-If climate simulation on grid cell states for a target date."
)
def run_sandbox_simulation(
    req: SimulationRequest,
    manager: StateManager = Depends(get_state_manager),
    sim_engine: ScenarioSimulationEngine = Depends(get_simulation_engine)
):
    # Pre-load active states for the simulation target date
    try:
        manager.refresh_states(req.date)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"No active snapshots found in twin manager for date {req.date} to simulate on: {str(e)}")

    t_start = time.perf_counter()
    try:
        result = sim_engine.run_simulation(req.date, req.scenario_type, req.parameter_value, req.name)
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation run failed: {str(e)}")
    finally:
        duration_ms = (time.perf_counter() - t_start) * 1000
        TwinHealthMonitor.record_latency("scenario_simulation", duration_ms)


@router.get(
    "/events",
    response_model=List[EventResponse],
    summary="Query climate event alerts",
    description="Retrieves active alerts for a specific date (forces anomaly detection) or compiles event history logs."
)
def get_climate_events(
    date: Optional[datetime.date] = Query(None, description="Observation date (if provided, triggers anomaly checks)"),
    manager: StateManager = Depends(get_state_manager),
    event_engine: ClimateEventEngine = Depends(get_event_engine)
):
    if date:
        # Trigger anomaly checks for this date
        try:
            manager.refresh_states(date)
        except Exception:
            raise HTTPException(status_code=400, detail=f"No active state snapshots found in StateManager for date {date} to run alerts on.")
            
        t_start = time.perf_counter()
        try:
            events = event_engine.detect_events(date)
            # Store detection logs in background history
            event_engine.store_event_history(date, events)
            return events
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to detect climate events: {str(e)}")
        finally:
            duration_ms = (time.perf_counter() - t_start) * 1000
            TwinHealthMonitor.record_latency("event_detection", duration_ms)
    else:
        # Return all past historical events
        try:
            return event_engine.get_event_history()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to retrieve event history logs: {str(e)}")


@router.get(
    "/health",
    summary="Get Digital Twin Health Report",
    description="Returns a detailed JSON health report containing status of database, pipeline, synchronization, memory, and performance."
)
def get_health_report(
    db: Session = Depends(get_db),
    manager: StateManager = Depends(get_state_manager),
    monitor: TwinHealthMonitor = Depends(get_health_monitor)
):
    try:
        report = monitor.generate_health_report(manager, db)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate health report: {str(e)}")


@router.get(
    "/metrics",
    summary="Get System Dashboard Metrics (Prometheus)",
    description="Returns system and performance metrics in the standard Prometheus exposition format."
)
def get_prometheus_metrics(
    db: Session = Depends(get_db),
    manager: StateManager = Depends(get_state_manager),
    monitor: TwinHealthMonitor = Depends(get_health_monitor)
):
    try:
        report = monitor.generate_health_report(manager, db)
        metrics_text = monitor.generate_prometheus_metrics(report)
        return Response(content=metrics_text, media_type="text/plain")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate metrics: {str(e)}")

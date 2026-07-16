import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Path, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.schemas.prediction_schemas import (
    PredictionResponse,
    PredictionRequest,
    BatchPredictionRequest,
    BatchPredictionResponse
)
from backend.services.prediction_service import DigitalTwinPredictionService
from backend.routes.state_routes import get_state_repo, get_state_manager

router = APIRouter(prefix="/predict", tags=["AI Prediction Engine"])

def get_prediction_service(
    manager=Depends(get_state_manager),
    repo=Depends(get_state_repo)
) -> DigitalTwinPredictionService:
    return DigitalTwinPredictionService(manager, repo)

@router.get(
    "/{grid_id}",
    response_model=PredictionResponse,
    summary="Get AI Climate Forecast for Grid Cell",
    description="Connects Digital Twin state engine to AI forecasting models to return 1, 3, 7, and 30-day climate predictions."
)
def get_grid_forecast(
    grid_id: str = Path(..., description="Unique grid cell identifier", example="IN_GRID_1300_8025"),
    date: Optional[datetime.date] = Query(None, description="Baseline observation date"),
    service: DigitalTwinPredictionService = Depends(get_prediction_service)
):
    try:
        return service.predict_for_grid(grid_id, date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed for grid '{grid_id}': {str(e)}")

@router.post(
    "",
    response_model=PredictionResponse,
    summary="Execute Scenario AI Prediction",
    description="Runs AI climate prediction with optional feature overrides for simulation analysis."
)
def run_scenario_prediction(
    req: PredictionRequest,
    service: DigitalTwinPredictionService = Depends(get_prediction_service)
):
    try:
        return service.predict_for_grid(req.grid_id, req.date, req.features)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scenario prediction failed: {str(e)}")

@router.post(
    "/batch",
    response_model=BatchPredictionResponse,
    summary="Batch AI Forecast for Multiple Grids",
    description="Runs multi-horizon AI predictions across a list of spatial grid cells."
)
def run_batch_prediction(
    req: BatchPredictionRequest,
    service: DigitalTwinPredictionService = Depends(get_prediction_service)
):
    try:
        preds = service.predict_batch(req.grid_ids, req.date)
        return BatchPredictionResponse(predictions=preds)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction failed: {str(e)}")

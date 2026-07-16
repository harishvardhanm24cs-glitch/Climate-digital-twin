import datetime
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class PredictionInterval(BaseModel):
    lower: float = Field(..., description="Lower bound of 95% prediction interval", example=10.1)
    upper: float = Field(..., description="Upper bound of 95% prediction interval", example=18.3)

class RecommendationItem(BaseModel):
    category: str = Field(..., description="Operational domain category (Potential Flood Risk, Suggested Reservoir Monitoring, Agriculture Advisory)", example="Potential Flood Risk")
    title: str = Field(..., description="Title summary of recommendation", example="Severe Inundation & Flash Flood Threat")
    recommendation: str = Field(..., description="Detailed actionable recommendation text", example="HIGH RISK: Predicted heavy rainfall (45 mm) will trigger acute surface runoff.")
    source_type: str = Field(..., description="Implementation provenance provenance label (rule-based or model-based)", example="model-based")
    priority: str = Field(..., description="Operational priority level (LOW, MEDIUM, HIGH, CRITICAL)", example="CRITICAL")

class HorizonForecast(BaseModel):
    horizon_days: int = Field(..., description="Forecast horizon in days (1, 3, 7, 30)", example=1)
    target_date: str = Field(..., description="Target date of predicted climate state", example="2026-06-28")
    predicted_rainfall: float = Field(..., description="Predicted daily rainfall in mm", example=14.2)
    rainfall_uncertainty: float = Field(..., description="Standard error uncertainty bounds for rainfall (± mm)", example=2.5)
    rainfall_interval: PredictionInterval = Field(..., description="95% prediction interval for rainfall")
    
    predicted_max_temperature: float = Field(..., description="Predicted maximum temperature in Celsius", example=34.8)
    max_temperature_uncertainty: float = Field(..., description="Standard error uncertainty bounds for max temperature (± °C)", example=1.2)
    max_temperature_interval: PredictionInterval = Field(..., description="95% prediction interval for max temperature")
    
    predicted_min_temperature: float = Field(..., description="Predicted minimum temperature in Celsius", example=24.5)
    min_temperature_uncertainty: float = Field(..., description="Standard error uncertainty bounds for min temperature (± °C)", example=1.0)
    min_temperature_interval: PredictionInterval = Field(..., description="95% prediction interval for min temperature")
    
    confidence_percentage: float = Field(..., description="Prediction confidence score percentage (0.0 to 100.0%)", example=94.0)
    main_factors: List[str] = Field(..., description="Top 3 climate drivers explaining this forecast", example=["Historical Rainfall (7-Day)", "Maximum Temperature", "Monsoonal Seasonality"])
    factor_attributions: Dict[str, float] = Field(..., description="Quantitative contribution of each factor", example={"Historical Rainfall (7-Day)": 12.4, "Maximum Temperature": -2.1})
    
    anomalies: List[Dict[str, Any]] = Field(..., description="Active climate anomalies detected via historical baseline deviations")
    recommendations: List[RecommendationItem] = Field(..., description="Actionable decision support advisories labeled as rule-based or model-based")

class PredictionResponse(BaseModel):
    grid_id: str = Field(..., description="Grid cell identifier", example="IN_GRID_1300_8025")
    base_date: str = Field(..., description="Baseline observation date", example="2026-06-27")
    model_name: str = Field(..., description="Active model name loaded from registry", example="LSTM_Forecast_v1")
    model_version: str = Field(..., description="Active model version", example="1.0.0")
    data_quality_score: float = Field(0.95, description="Fused multi-source data quality score from 0.0 to 1.0", example=0.95)
    horizons: List[HorizonForecast] = Field(..., description="List of multi-horizon climate forecasts enriched with XAI explanations, confidence bounds, anomalies, and decision support advisories")

class PredictionRequest(BaseModel):
    grid_id: str = Field(..., description="Target grid cell identifier", example="IN_GRID_1300_8025")
    date: Optional[datetime.date] = Field(None, description="Observation date (defaults to latest available state)")
    features: Optional[Dict[str, Any]] = Field(None, description="Optional override features for simulation sandbox predictions")

class BatchPredictionRequest(BaseModel):
    grid_ids: List[str] = Field(..., description="List of target grid cell identifiers", example=["IN_GRID_1300_8025", "IN_GRID_1300_8050"])
    date: Optional[datetime.date] = Field(None, description="Observation date")

class BatchPredictionResponse(BaseModel):
    predictions: List[PredictionResponse] = Field(..., description="List of grid cell forecast responses")

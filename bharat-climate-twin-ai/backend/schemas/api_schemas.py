from pydantic import BaseModel, Field
import datetime
from typing import Dict, Any, List, Optional

class GridStateResponse(BaseModel):
    grid_id: str = Field(..., description="Unique grid cell identifier", example="TN_GRID_000001")
    timestamp: datetime.datetime = Field(..., description="Date/Time of the observation snapshot")
    rainfall: Optional[float] = Field(None, description="24-hour rainfall total in mm", example=12.5)
    max_temperature: Optional[float] = Field(None, description="Daily maximum temperature in Celsius", example=35.0)
    min_temperature: Optional[float] = Field(None, description="Daily minimum temperature in Celsius", example=24.0)
    risk_score: float = Field(..., description="Risk index score from 0.0 to 5.0", example=1.5)
    status: str = Field(..., description="Alert status (NORMAL, WARNING, CRITICAL)", example="NORMAL")
    version: int = Field(..., description="State version number", example=1)
    last_updated: datetime.datetime = Field(..., description="Timestamp when state was last modified")

    class Config:
        orm_mode = True
        from_attributes = True


class SimulationRequest(BaseModel):
    date: datetime.date = Field(..., description="Target date for the simulation run", example="2026-06-25")
    scenario_type: str = Field(
        ...,
        description="Type of simulation scenario (temperature_increase, rainfall_increase, rainfall_decrease, heatwave, drought)",
        example="temperature_increase"
    )
    parameter_value: float = Field(
        ...,
        description="Parameter value for simulation (e.g. degrees offset or percentage scale)",
        example=2.0
    )
    name: Optional[str] = Field(None, description="Custom name for the simulation run", example="2C Temp Increase Run")


class SimulationSummary(BaseModel):
    average_max_temperature_before: float = Field(..., example=34.5)
    average_max_temperature_after: float = Field(..., example=36.5)
    average_rainfall_before: float = Field(..., example=12.3)
    average_rainfall_after: float = Field(..., example=12.3)
    average_risk_score_before: float = Field(..., example=1.2)
    average_risk_score_after: float = Field(..., example=1.6)
    transitions: Dict[str, int] = Field(
        ...,
        description="Metrics on grid cell warning state transitions",
        example={"normal_to_warning": 2, "normal_to_critical": 0, "no_change": 389}
    )


class SimulationResponse(BaseModel):
    simulation_id: str = Field(..., description="Unique simulation run identifier")
    name: str = Field(..., description="Name of the simulation run")
    timestamp: str = Field(..., description="Execution timestamp")
    date: str = Field(..., description="Simulation target date")
    scenario_type: str = Field(..., description="Scenario type executed")
    parameter_value: float = Field(..., description="Parameter value used")
    summary: SimulationSummary = Field(..., description="Aggregated statistics before and after simulation")
    grids: List[GridStateResponse] = Field(..., description="List of simulated grid cell states")


class EventResponse(BaseModel):
    event_id: str = Field(..., description="Unique anomaly event identifier")
    grid_id: str = Field(..., description="Grid cell identifier")
    event_type: str = Field(..., description="Event classification (heavy_rainfall, heatwave, drought, flood_risk)")
    date: str = Field(..., description="Date of the anomaly occurrence")
    severity: str = Field(..., description="Severity level (WARNING, CRITICAL)")
    confidence: float = Field(..., description="Confidence score from 0.0 to 1.0", example=0.85)
    description: str = Field(..., description="Human-readable event text description")
    metrics: Dict[str, Any] = Field(..., description="Associated climate measurements")
    status: str = Field(..., description="Event status (ACTIVE, RESOLVED)")

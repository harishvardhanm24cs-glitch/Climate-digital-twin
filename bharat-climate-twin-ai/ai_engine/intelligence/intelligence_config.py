import os
from dataclasses import dataclass, field
from typing import Dict, Any, List

@dataclass
class ClimateIntelligenceConfig:
    """
    Configuration management for the Climate Intelligence Engine.
    Supports prediction horizons, satellite integration placeholders (INSAT, Bhuvan, MOSDAC),
    feature toggles, and quality assessment validation thresholds.
    """
    version: str = "2.0.0"
    prediction_horizons: List[int] = field(default_factory=lambda: [1, 3, 7, 30])
    
    # Feature Toggles
    enable_validation: bool = True
    enable_quality_assessment: bool = True
    enable_event_dispatch: bool = True
    enable_state_serialization: bool = True
    
    # Future Earth Observation Space Integration Placeholders
    insat_satellite_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": False,
        "satellite_series": "INSAT-3D/3DR",
        "channels": ["TIR1", "TIR2", "MIR", "SWIR"],
        "endpoint": "https://mosdac.gov.in/api/insat3d"
    })
    
    bhuvan_gis_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": False,
        "portal": "ISRO Bhuvan Geo-Platform",
        "layers": ["LULC_250k", "Geomorphology", "Soil_Texture"],
        "endpoint": "https://bhuvan.nrsc.gov.in/wms"
    })
    
    mosdac_archive_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": False,
        "archive_type": "Oceanographic & Meteorological Data",
        "products": ["SST", "SCATSAT_WIND", "OCEANSAT_OCM"],
        "endpoint": "https://mosdac.gov.in/data"
    })
    
    # Model Configuration Placeholders
    model_placeholders: Dict[str, Any] = field(default_factory=lambda: {
        "default_architecture": "LSTM",
        "fallback_architecture": "RandomForest",
        "batch_size": 64
    })
    
    # Quality & Validation Threshold Configuration
    validation_thresholds: Dict[str, Any] = field(default_factory=lambda: {
        "min_temperature_lower": -10.0,
        "max_temperature_upper": 55.0,
        "max_daily_rainfall": 500.0,
        "max_risk_score": 10.0,
        "max_freshness_hours": 48.0
    })

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "prediction_horizons": self.prediction_horizons,
            "enable_validation": self.enable_validation,
            "insat_satellite_config": self.insat_satellite_config,
            "bhuvan_gis_config": self.bhuvan_gis_config,
            "mosdac_archive_config": self.mosdac_archive_config,
            "validation_thresholds": self.validation_thresholds
        }

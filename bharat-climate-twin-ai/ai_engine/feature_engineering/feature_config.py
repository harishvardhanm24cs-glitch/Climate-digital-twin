from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class ClimateFeatureConfig:
    """
    Configuration management for the Climate Feature Engineering Engine.
    Houses rolling window sizes (3, 7, 30 days), anomaly z-score thresholds,
    feature category toggles, and spatial grid constants.
    """
    version: str = "2.0.0"
    rolling_windows: List[int] = field(default_factory=lambda: [3, 7, 30])
    
    # Feature Category Toggles
    enable_rolling_features: bool = True
    enable_intelligence_features: bool = True
    enable_calendar_features: bool = True
    enable_spatial_features: bool = True
    enable_anomaly_features: bool = True
    enable_quality_features: bool = True
    
    # Baseline & Anomaly Thresholds
    z_score_threshold: float = 2.5
    heatwave_temp_threshold: float = 40.0
    cold_wave_temp_threshold: float = 10.0
    extreme_rain_threshold: float = 100.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "rolling_windows": self.rolling_windows,
            "enable_rolling_features": self.enable_rolling_features,
            "z_score_threshold": self.z_score_threshold
        }

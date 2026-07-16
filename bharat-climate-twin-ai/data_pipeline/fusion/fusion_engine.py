import datetime
import numpy as np
from typing import Dict, Any, List, Optional

class MultiSourceDataFusionEngine:
    """
    Space-Grade Multi-Source Data Fusion Engine.
    Fuses heterogeneous observations from IMD, INSAT-3D/3DR satellites, MOSDAC archives,
    and real-time Automatic Weather Stations (AWS) into unified spatial tensors with Data Quality Indexing.
    """
    
    SOURCE_WEIGHTS: Dict[str, float] = {
        "imd_gridded": 0.40,
        "insat_satellite": 0.30,
        "mosdac_ocean": 0.15,
        "aws_stations": 0.15
    }

    def fuse_grid_observations(
        self,
        grid_id: str,
        base_features: Dict[str, Any],
        insat_telemetry: Optional[Dict[str, Any]] = None,
        mosdac_telemetry: Optional[Dict[str, Any]] = None,
        aws_observation: Optional[Dict[str, Any]] = None
    ) -> Tuple[Dict[str, Any], float]:
        """
        Fuses multi-satellite and ground station feeds into a single observation vector
        and computes a unified Data Quality Index Score (0.0 to 1.0).
        """
        fused_features = dict(base_features)
        quality_components = []

        # 1. IMD Gridded Base Component
        imd_rain = float(base_features.get("rainfall", 0.0))
        imd_temp = float(base_features.get("max_temperature", 30.0))
        quality_components.append(1.0 if imd_temp > -50.0 else 0.5)

        # 2. INSAT Satellite Subsystem Fusion
        if insat_telemetry:
            insat_ir_temp = float(insat_telemetry.get("ir_brightness_temp", 295.0))
            insat_moisture = float(insat_telemetry.get("vapor_channel", 12.0))
            fused_features["insat_ir_brightness_temp"] = insat_ir_temp
            fused_features["insat_vapor_channel"] = insat_moisture
            quality_components.append(0.95)
        else:
            # Synthetic proxy derived from IMD thermal values
            fused_features["insat_ir_brightness_temp"] = round(300.0 - imd_temp, 2)
            fused_features["insat_vapor_channel"] = round(imd_rain * 0.4 + 10.0, 2)
            quality_components.append(0.80)

        # 3. MOSDAC Satellite Ocean Telemetry Fusion
        if mosdac_telemetry:
            sst = float(mosdac_telemetry.get("sea_surface_temp", 28.5))
            fused_features["mosdac_sst"] = sst
            quality_components.append(0.90)
        else:
            fused_features["mosdac_sst"] = 28.5
            quality_components.append(0.75)

        # 4. AWS Ground Station Real-Time Stream Fusion
        if aws_observation:
            aws_rain = float(aws_observation.get("rainfall", imd_rain))
            aws_temp = float(aws_observation.get("temperature", imd_temp))
            # Perform sensor weighted cross-validation merge
            fused_features["rainfall"] = round(imd_rain * 0.7 + aws_rain * 0.3, 2)
            fused_features["max_temperature"] = round(imd_temp * 0.7 + aws_temp * 0.3, 2)
            fused_features["aws_station_sync"] = 1.0
            quality_components.append(1.0)
        else:
            fused_features["aws_station_sync"] = 0.0
            quality_components.append(0.70)

        # Compute composite Data Quality Score (0.0 to 1.0)
        data_quality_score = float(np.mean(quality_components))
        fused_features["data_quality_score"] = round(data_quality_score, 3)

        return fused_features, round(data_quality_score, 3)

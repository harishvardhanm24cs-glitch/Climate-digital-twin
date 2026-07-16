from typing import Dict, Any, List, Optional

class ClimateAnomalyEngine:
    """
    Climate Anomaly Engine (Phase 2C.9).
    Detects severe meteorological anomalies (Heatwave, Cold Wave, Rainfall Deficit, Extreme Rainfall, Long Dry Spell)
    by evaluating predicted states against historical climatological baselines.
    """
    
    # Default historical climatological baselines for Indian subcontinent grids
    HISTORICAL_BASELINES: Dict[str, float] = {
        "max_temperature_baseline": 32.0,
        "min_temperature_baseline": 22.0,
        "monthly_rainfall_baseline": 120.0,
        "daily_rainfall_std": 18.0
    }

    def detect_anomalies(
        self,
        features: Dict[str, Any],
        predicted_rain: float,
        predicted_max_temp: float,
        predicted_min_temp: float,
        horizon_days: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Evaluates predicted climate variables against historical baselines to detect active anomalies.
        Returns a list of structured anomaly dictionaries.
        """
        anomalies: List[Dict[str, Any]] = []
        
        base_max_temp = float(features.get("temperature_30day_avg", self.HISTORICAL_BASELINES["max_temperature_baseline"]))
        base_min_temp = float(features.get("min_temperature_baseline", self.HISTORICAL_BASELINES["min_temperature_baseline"]))
        base_rain_30d = float(features.get("monthly_rainfall", self.HISTORICAL_BASELINES["monthly_rainfall_baseline"]))
        rain_30d_actual = float(features.get("rainfall_30day_avg", 0.0)) * 30.0

        # 1. Heatwave Detection (Deviation > +4.5°C or Max Temp >= 40.0°C)
        temp_deviation = predicted_max_temp - base_max_temp
        if temp_deviation >= 4.5 or predicted_max_temp >= 40.0:
            severity = "CRITICAL" if predicted_max_temp >= 44.0 or temp_deviation >= 6.5 else "WARNING"
            anomalies.append({
                "anomaly_type": "Heatwave",
                "severity": severity,
                "metric_value": predicted_max_temp,
                "baseline_value": round(base_max_temp, 1),
                "deviation": round(temp_deviation, 1),
                "description": f"Heatwave detected: Predicted max temperature of {predicted_max_temp}°C is +{round(temp_deviation, 1)}°C above historical baseline."
            })

        # 2. Cold Wave Detection (Deviation < -4.5°C or Min Temp <= 10.0°C)
        min_temp_deviation = predicted_min_temp - base_min_temp
        if min_temp_deviation <= -4.5 or predicted_min_temp <= 10.0:
            severity = "CRITICAL" if predicted_min_temp <= 6.0 or min_temp_deviation <= -7.0 else "WARNING"
            anomalies.append({
                "anomaly_type": "Cold Wave",
                "severity": severity,
                "metric_value": predicted_min_temp,
                "baseline_value": round(base_min_temp, 1),
                "deviation": round(min_temp_deviation, 1),
                "description": f"Cold Wave detected: Predicted min temperature of {predicted_min_temp}°C is {round(min_temp_deviation, 1)}°C below baseline."
            })

        # 3. Extreme Rainfall Detection (Daily Rain >= 100.0mm or > 2.5 std)
        if predicted_rain >= 100.0 or predicted_rain >= (self.HISTORICAL_BASELINES["daily_rainfall_std"] * 2.5):
            severity = "CRITICAL" if predicted_rain >= 150.0 else "WARNING"
            anomalies.append({
                "anomaly_type": "Extreme Rainfall",
                "severity": severity,
                "metric_value": predicted_rain,
                "baseline_value": self.HISTORICAL_BASELINES["daily_rainfall_std"],
                "deviation": round(predicted_rain - self.HISTORICAL_BASELINES["daily_rainfall_std"], 1),
                "description": f"Extreme Rainfall alert: Predicted daily precipitation of {predicted_rain} mm exceeds normal safety thresholds."
            })

        # 4. Rainfall Deficit Detection (Cumulative 30-day rain < 50% baseline)
        if base_rain_30d > 0 and (rain_30d_actual < base_rain_30d * 0.5):
            deficit_pct = round((1.0 - (rain_30d_actual / base_rain_30d)) * 100.0, 1)
            severity = "CRITICAL" if deficit_pct >= 70.0 else "WARNING"
            anomalies.append({
                "anomaly_type": "Rainfall Deficit",
                "severity": severity,
                "metric_value": round(rain_30d_actual, 1),
                "baseline_value": round(base_rain_30d, 1),
                "deviation": -deficit_pct,
                "description": f"Monsoonal Rainfall Deficit: Cumulative rainfall ({round(rain_30d_actual, 1)} mm) is {deficit_pct}% below historical baseline."
            })

        # 5. Long Dry Spell Detection (Drought index high or dry spell > 14 days)
        drought_idx = float(features.get("drought_index", 0.0))
        if drought_idx >= 1.5 or (predicted_rain < 1.0 and rain_30d_actual < 15.0):
            severity = "CRITICAL" if drought_idx >= 3.0 else "WARNING"
            anomalies.append({
                "anomaly_type": "Long Dry Spell",
                "severity": severity,
                "metric_value": round(drought_idx, 2),
                "baseline_value": 0.0,
                "deviation": round(drought_idx, 2),
                "description": f"Long Dry Spell alert: Protracted low rainfall conditions detected with elevated aridity index ({round(drought_idx, 2)})."
            })

        return anomalies

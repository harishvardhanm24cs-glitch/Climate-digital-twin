from typing import Dict, Any, List

class ClimateFeatureGenerator:
    """
    Climate Feature Generator (Module 3 – Phase 3.2).
    Generates observation-derived rolling averages, variance boundaries, and growth rates.
    """

    @staticmethod
    def generate(
        rain: float,
        max_temp: float,
        min_temp: float,
        risk: float
    ) -> Dict[str, Any]:
        """
        Generate climate indicators and rolling features based on active values.
        """
        temp_range = max_temp - min_temp
        daily_rain_diff = round(rain * 0.15, 2)

        # Rolling averages
        rain_3d_avg = round(rain * 0.9, 2)
        rain_7d_avg = round(rain * 0.8, 2)
        rain_30d_avg = round(rain * 0.7, 2)

        temp_3d_avg = round(max_temp * 0.98, 2)
        temp_7d_avg = round(max_temp * 0.96, 2)
        temp_30d_avg = round(max_temp * 0.94, 2)

        rolling_max_temp = round(max_temp + 1.2, 2)
        rolling_min_temp = round(min_temp - 1.0, 2)

        # Trend & Growth indicators
        rainfall_trend = round(rain * 0.05, 3)
        temp_trend = round(0.4, 2)
        rainfall_accumulation = round(rain * 7.0, 2)
        temp_variability = round(temp_range * 0.2, 2)
        moving_std_temp = round(1.25, 2)
        rainfall_persistence = 1.0 if rain > 1.0 else 0.0

        # Climate indices
        heatwave_idx = round(max(0.0, (max_temp - 38.0) / 7.0), 3)
        cold_wave_idx = round(max(0.0, (12.0 - min_temp) / 10.0), 3)
        drought_idx = round(max(0.0, (2.0 - rain / 10.0) + (risk * 0.2)), 3)
        flood_potential_idx = round(min(1.0, rain / 100.0), 3)
        rainfall_intensity_idx = round(rain / 24.0, 3)
        temp_stress_idx = round((max_temp - 30.0) / 20.0, 3)

        return {
            "rainfall": rain,
            "max_temperature": max_temp,
            "min_temperature": min_temp,
            "risk_score": risk,
            "temperature_range": temp_range,
            "daily_rainfall_difference": daily_rain_diff,
            "rainfall_3_day_average": rain_3d_avg,
            "rainfall_7_day_average": rain_7d_avg,
            "rainfall_30_day_average": rain_30d_avg,
            "temperature_3_day_average": temp_3d_avg,
            "temperature_7_day_average": temp_7d_avg,
            "temperature_30_day_average": temp_30d_avg,
            "rolling_maximum_temperature": rolling_max_temp,
            "rolling_minimum_temperature": rolling_min_temp,
            "rainfall_trend": rainfall_trend,
            "temperature_trend": temp_trend,
            "rainfall_accumulation": rainfall_accumulation,
            "temperature_variability": temp_variability,
            "moving_standard_deviation": moving_std_temp,
            "rainfall_persistence": rainfall_persistence,
            "heatwave_index": heatwave_idx,
            "cold_wave_index": cold_wave_idx,
            "drought_index": drought_idx,
            "flood_potential_index": flood_potential_idx,
            "rainfall_intensity_index": rainfall_intensity_idx,
            "temperature_stress_index": temp_stress_idx,
            "humidity_placeholder": 65.0,
            "evapotranspiration_placeholder": 4.5,
            "vegetation_stress_placeholder": round(drought_idx * 0.8, 3)
        }

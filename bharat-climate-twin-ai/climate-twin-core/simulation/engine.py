# Bharat Climate Twin AI — Physical Simulation Core Engine
# Implements physical limits, feedbacks, and thermodynamic feedback loops.

import math
from typing import Dict, List, Any


class ClimateSimulationEngine:
    """
    Core thermodynamic and numerical solver simulating Indian climate pathways (2020-2100).
    Conforms to physical equations of ocean expansion, glacial melt runoffs, and carbon radiative forcing.
    """
    
    # Pre-industrial baseline references
    BASE_CO2_PPM = 280.0
    CLIMATE_SENSITIVITY_DOUBLE_CO2 = 3.0  # Celsius sensitivity
    
    def __init__(self, baseline_year: int = 2020, initial_temp_anomaly: float = 1.15):
        self.baseline_year = baseline_year
        self.initial_temp_anomaly = initial_temp_anomaly
        
    def calculate_co2_forcing(self, current_co2_ppm: float) -> float:
        """
        Computes radiative carbon forcing anomaly (°C) using standard logarithmic formula.
        Equation: Anomaly = Lambda * log2(CO2 / CO2_baseline)
        """
        if current_co2_ppm <= 0:
            return 0.0
        return self.CLIMATE_SENSITIVITY_DOUBLE_CO2 * math.log2(current_co2_ppm / self.BASE_CO2_PPM)

    def calculate_albedo_feedback_multiplier(self, current_temp_anomaly: float) -> float:
        """
        Feedback Loop: Arctic Ice Loss / Albedo reduction.
        Warming melts ice -> decreases reflectivity -> increases thermal absorption.
        Ice reaches 100% loss around 2.2C anomaly, yielding +22% additional heating.
        """
        ice_loss_pct = max(0.0, min(100.0, (current_temp_anomaly / 2.2) * 100.0))
        albedo_warming_multiplier = 1.0 + (ice_loss_pct / 100.0) * 0.22
        return albedo_warming_multiplier

    def simulate_year_step(
        self, 
        current_co2: float, 
        current_temp: float, 
        current_sea_level: float, 
        net_emissions_gt: float,
        year_index: int
    ) -> Dict[str, Any]:
        """
        Advances the physical twin state by a single year time step.
        """
        # 1. Add emissions to atmosphere (roughly 1 Gt CO2 = 0.128 ppm retention)
        ppm_increase = net_emissions_gt * 0.128
        new_co2 = max(300.0, current_co2 + ppm_increase)

        # 2. Compute target temperature based on logarithmic forcing & albedo feedback
        base_forcing = self.calculate_co2_forcing(new_co2)
        albedo_mult = self.calculate_albedo_feedback_multiplier(current_temp)
        target_anomaly = base_forcing * albedo_mult

        # 3. Apply thermal inertia of oceans (smooth transition factor of 0.15)
        new_temp = current_temp + (target_anomaly - current_temp) * 0.15

        # 4. Sea Level Rise: thermal expansion + ice sheet melt runoffs
        # 0.58cm annual baseline rise per degree Celsius anomaly, with acceleration over elapsed years
        annual_slr = new_temp * 0.58 + (year_index * 0.005)
        new_sea_level = current_sea_level + annual_slr

        # 5. Extreme weather risk multiplier
        extreme_weather_freq = 1.0 + math.pow(max(0.0, new_temp), 2.2)

        return {
            "co2_ppm": round(new_co2, 2),
            "temp_anomaly": round(new_temp, 2),
            "sea_level_rise_cm": round(new_sea_level, 2),
            "extreme_weather_multiplier": round(extreme_weather_freq, 2),
            "is_tipping_cascade": new_temp > 2.3
        }

    def run_simulation(
        self, 
        years: int, 
        emissions_trajectory: List[float], 
        initial_co2: float = 412.5
    ) -> List[Dict[str, Any]]:
        """
        Runs a multi-year climate trajectory simulation.
        """
        results = []
        current_co2 = initial_co2
        current_temp = self.initial_temp_anomaly
        current_sea_level = 0.0

        for idx in range(min(years, len(emissions_trajectory))):
            step_result = self.simulate_year_step(
                current_co2=current_co2,
                current_temp=current_temp,
                current_sea_level=current_sea_level,
                net_emissions_gt=emissions_trajectory[idx],
                year_index=idx
            )
            results.append({
                "year": self.baseline_year + idx,
                **step_result
            })
            
            # Carry over states
            current_co2 = step_result["co2_ppm"]
            current_temp = step_result["temp_anomaly"]
            current_sea_level = step_result["sea_level_rise_cm"]

        return results

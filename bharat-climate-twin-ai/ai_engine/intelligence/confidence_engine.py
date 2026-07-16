import math
from typing import Dict, Any, Optional, Tuple

class ClimateConfidenceEngine:
    """
    Scientific Confidence & Uncertainty Engine.
    Quantifies standard error uncertainties and calculates 95% prediction intervals
    across multi-horizon climate forecasts.
    """
    
    BASE_UNCERTAINTIES: Dict[str, float] = {
        "rainfall": 2.5,
        "max_temperature": 1.2,
        "min_temperature": 1.0
    }

    def calculate_uncertainty(
        self,
        variable_name: str,
        horizon_days: int,
        model_metrics: Optional[Dict[str, Any]] = None
    ) -> float:
        """
        Calculates standard error uncertainty (± value) scaled by prediction horizon distance.
        """
        base = self.BASE_UNCERTAINTIES.get(variable_name.lower(), 1.5)
        
        # Horizon distance scaling multiplier
        if variable_name.lower() == "rainfall":
            horizon_factor = 1.0 + (math.log(max(1, horizon_days)) * 0.45)
        else:
            horizon_factor = 1.0 + (0.12 * math.sqrt(max(1, horizon_days)))

        uncertainty = base * horizon_factor

        # Adjust based on model RMSE if available in registry metrics
        if model_metrics and "rmse" in model_metrics:
            rmse = float(model_metrics["rmse"])
            uncertainty = (uncertainty * 0.6) + (rmse * 0.4)

        return round(uncertainty, 2)

    def compute_prediction_interval(
        self,
        point_estimate: float,
        uncertainty: float,
        is_non_negative: bool = False,
        confidence_level: float = 0.95
    ) -> Dict[str, float]:
        """
        Computes lower and upper prediction interval bounds (defaults to 95% CI, z = 1.96).
        Floors non-negative variables (like rainfall) at 0.0 mm.
        """
        z_score = 1.96 if abs(confidence_level - 0.95) < 0.01 else 1.645
        margin = z_score * uncertainty
        
        lower = point_estimate - margin
        upper = point_estimate + margin

        if is_non_negative:
            lower = max(0.0, lower)

        return {
            "lower": round(lower, 2),
            "upper": round(upper, 2)
        }

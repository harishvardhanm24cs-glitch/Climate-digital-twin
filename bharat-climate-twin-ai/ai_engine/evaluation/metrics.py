import numpy as np
import pandas as pd
from typing import Dict, Any, List, Union, Tuple, Optional

class ClimateModelEvaluator:
    """
    Evaluator computing standard regression metrics for climate model predictions.
    Supports RMSE, MAE, R², and MAPE calculations across multi-variable and multi-horizon outputs.
    """
    
    @staticmethod
    def calculate_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculates Root Mean Squared Error (RMSE)."""
        y_true = np.asarray(y_true, dtype=np.float64)
        y_pred = np.asarray(y_pred, dtype=np.float64)
        if len(y_true) == 0:
            return 0.0
        mse = np.mean((y_true - y_pred) ** 2)
        return float(np.sqrt(mse))

    @staticmethod
    def calculate_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculates Mean Absolute Error (MAE)."""
        y_true = np.asarray(y_true, dtype=np.float64)
        y_pred = np.asarray(y_pred, dtype=np.float64)
        if len(y_true) == 0:
            return 0.0
        return float(np.mean(np.abs(y_true - y_pred)))

    @staticmethod
    def calculate_r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculates Coefficient of Determination (R²)."""
        y_true = np.asarray(y_true, dtype=np.float64)
        y_pred = np.asarray(y_pred, dtype=np.float64)
        if len(y_true) == 0:
            return 0.0
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        if ss_tot == 0.0:
            return 1.0 if ss_res == 0.0 else 0.0
        return float(1.0 - (ss_res / ss_tot))

    @staticmethod
    def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray, epsilon: float = 1e-3) -> float:
        """
        Calculates Mean Absolute Percentage Error (MAPE).
        Includes epsilon buffer to prevent division by zero for zero rainfall observations.
        """
        y_true = np.asarray(y_true, dtype=np.float64)
        y_pred = np.asarray(y_pred, dtype=np.float64)
        if len(y_true) == 0:
            return 0.0
        denom = np.maximum(np.abs(y_true), epsilon)
        mape = np.mean(np.abs((y_true - y_pred) / denom)) * 100.0
        return float(mape)

    def evaluate_predictions(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        target_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Computes comprehensive evaluation dictionary containing overall and per-variable metrics.
        """
        y_true = np.asarray(y_true, dtype=np.float64)
        y_pred = np.asarray(y_pred, dtype=np.float64)
        
        # Reshape 1D to 2D if necessary
        if y_true.ndim == 1:
            y_true = y_true.reshape(-1, 1)
            y_pred = y_pred.reshape(-1, 1)

        num_targets = y_true.shape[1]
        if target_names is None:
            target_names = [f"target_{i}" for i in range(num_targets)]

        metrics: Dict[str, Any] = {
            "overall": {
                "rmse": round(self.calculate_rmse(y_true, y_pred), 4),
                "mae": round(self.calculate_mae(y_true, y_pred), 4),
                "r2": round(self.calculate_r2(y_true, y_pred), 4),
                "mape": round(self.calculate_mape(y_true, y_pred), 4)
            },
            "per_variable": {}
        }

        for i, name in enumerate(target_names):
            t_col = y_true[:, i]
            p_col = y_pred[:, i]
            metrics["per_variable"][name] = {
                "rmse": round(self.calculate_rmse(t_col, p_col), 4),
                "mae": round(self.calculate_mae(t_col, p_col), 4),
                "r2": round(self.calculate_r2(t_col, p_col), 4),
                "mape": round(self.calculate_mape(t_col, p_col), 4)
            }

        return metrics

import itertools
import random
import numpy as np
from typing import Dict, Any, List, Callable, Tuple, Optional
from ai_engine.evaluation.metrics import ClimateModelEvaluator

class HyperparameterTuner:
    """
    Executes automated grid search and random search hyperparameter optimization
    to discover top-performing model configurations for climate forecasting.
    """
    def __init__(self, mode: str = "grid", max_evals: int = 10):
        self.mode = mode.lower()
        self.max_evals = max_evals
        self.evaluator = ClimateModelEvaluator()

    def _generate_grid_candidates(self, param_grid: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
        """Generates Cartesian product of hyperparameter grid lists."""
        keys, values = zip(*param_grid.items())
        candidates = [dict(zip(keys, v)) for v in itertools.product(*values)]
        if self.mode == "random" and len(candidates) > self.max_evals:
            random.seed(42)
            candidates = random.sample(candidates, self.max_evals)
        return candidates[:self.max_evals]

    def search(
        self,
        X_train: np.ndarray,
        Y_train: np.ndarray,
        X_val: np.ndarray,
        Y_val: np.ndarray,
        param_grid: Dict[str, List[Any]],
        train_builder_fn: Callable[[Dict[str, Any], np.ndarray, np.ndarray], Any],
        predict_fn: Callable[[Any, np.ndarray], np.ndarray]
    ) -> Tuple[Dict[str, Any], float, List[Dict[str, Any]]]:
        """
        Runs search loop evaluating candidates against validation set RMSE.
        Returns (best_params, best_score, trial_logs).
        """
        candidates = self._generate_grid_candidates(param_grid)
        best_score = float("inf")
        best_params = candidates[0] if candidates else {}
        trial_logs = []

        for trial_idx, params in enumerate(candidates):
            try:
                model = train_builder_fn(params, X_train, Y_train)
                Y_pred = predict_fn(model, X_val)
                rmse = self.evaluator.calculate_rmse(Y_val, Y_pred)

                trial_logs.append({
                    "trial": trial_idx + 1,
                    "params": params,
                    "rmse": round(rmse, 4)
                })

                if rmse < best_score:
                    best_score = rmse
                    best_params = params
            except Exception as e:
                trial_logs.append({
                    "trial": trial_idx + 1,
                    "params": params,
                    "error": str(e)
                })

        return best_params, round(best_score, 4), trial_logs

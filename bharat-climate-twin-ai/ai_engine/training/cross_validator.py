import numpy as np
from typing import Dict, Any, List, Callable
from ai_engine.evaluation.metrics import ClimateModelEvaluator

class TimeSplitCrossValidator:
    """
    Executes time-series cross-validation across sequential expanding window folds.
    Prevents temporal data leakage and records cross-fold metrics stability.
    """
    def __init__(self, n_splits: int = 5):
        self.n_splits = n_splits
        self.evaluator = ClimateModelEvaluator()

    def split_indices(self, n_samples: int) -> List[Tuple[np.ndarray, np.ndarray]]:
        """Generates expanding window train/test indices for n_splits."""
        splits = []
        min_train_size = int(n_samples * 0.4)
        test_size = int((n_samples - min_train_size) / self.n_splits)

        for i in range(self.n_splits):
            train_end = min_train_size + (i * test_size)
            test_end = min(train_end + test_size, n_samples)
            
            train_idx = np.arange(0, train_end)
            test_idx = np.arange(train_end, test_end)
            splits.append((train_idx, test_idx))

        return splits

    def validate(
        self,
        X: np.ndarray,
        Y: np.ndarray,
        train_fn: Callable[[np.ndarray, np.ndarray], Any],
        predict_fn: Callable[[Any, np.ndarray], np.ndarray],
        target_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Runs cross-validation loop.
        train_fn(X_tr, Y_tr) -> trained_model
        predict_fn(model, X_te) -> Y_pred
        """
        splits = self.split_indices(len(X))
        fold_results = []
        rmse_list = []
        r2_list = []

        for fold_idx, (train_idx, test_idx) in enumerate(splits):
            X_tr, Y_tr = X[train_idx], Y[train_idx]
            X_te, Y_te = X[test_idx], Y[test_idx]

            model = train_fn(X_tr, Y_tr)
            Y_pred = predict_fn(model, X_te)

            metrics = self.evaluator.evaluate_predictions(Y_te, Y_pred, target_names=target_names)
            fold_results.append({
                "fold": fold_idx + 1,
                "metrics": metrics["overall"]
            })
            rmse_list.append(metrics["overall"]["rmse"])
            r2_list.append(metrics["overall"]["r2"])

        return {
            "num_folds": self.n_splits,
            "fold_details": fold_results,
            "mean_rmse": round(float(np.mean(rmse_list)), 4),
            "std_rmse": round(float(np.std(rmse_list)), 4),
            "mean_r2": round(float(np.mean(r2_list)), 4),
            "std_r2": round(float(np.std(r2_list)), 4)
        }

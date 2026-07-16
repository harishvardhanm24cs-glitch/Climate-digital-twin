import os
import time
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional

from ai_engine.training.dataset_splitter import ClimateDatasetSplitter
from ai_engine.training.cross_validator import TimeSplitCrossValidator
from ai_engine.training.hyperparameter_search import HyperparameterTuner
from ai_engine.training.trainer import ClimateModelTrainer
from ai_engine.evaluation.metrics import ClimateModelEvaluator
from ai_engine.evaluation.report_generator import TrainingReportGenerator
from ai_engine.models.model_store import ModelStoreManager
from ai_engine.models.registry import ClimateModelRegistry

class ProductionRetrainingPipeline:
    """
    End-to-End Automated Retraining Orchestrator integrated with Phase 2C.5 Model Registry.
    Measures training execution duration, computes dataset provenance hashes, tracks versions,
    evaluates benchmarks (RMSE, MAE, R², MAPE), and manages deployment promotion.
    """
    def __init__(
        self,
        data_path: str = "climate_features.csv",
        output_dir: str = "ai-engine/reports",
        weights_dir: str = "ai-engine/weights"
    ):
        self.data_path = data_path
        self.splitter = ClimateDatasetSplitter()
        self.evaluator = ClimateModelEvaluator()
        self.report_gen = TrainingReportGenerator(output_dir=output_dir)
        self.model_store = ModelStoreManager(storage_dir=weights_dir)
        self.registry = ClimateModelRegistry(registry_dir=weights_dir)

    def execute_retraining(
        self,
        model_name: str = "LSTM_Forecast_v1",
        model_type: str = "lstm",
        param_grid: Optional[Dict[str, Any]] = None,
        version: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes complete automated retraining workflow with full registry logging.
        """
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Retraining dataset not found at path '{self.data_path}'.")

        start_time = time.time()

        # 1. Load Dataset & Dataset Provenance
        df = pd.read_csv(self.data_path)
        dataset_hash = ClimateModelRegistry.compute_dataset_hash(self.data_path)
        dataset_info = {
            "dataset_path": self.data_path,
            "dataset_hash": dataset_hash,
            "num_samples": len(df)
        }

        X, Y, feature_names, target_names = self.splitter.prepare_features_and_targets(df)
        dataset_info["target_variables"] = target_names

        # Determine Version Number
        if version is None:
            existing_versions = self.registry.list_versions(model_name)
            version = f"1.0.{len(existing_versions)}"

        # 2. Train / Validation / Test Split (70% / 15% / 15%)
        X_train, Y_train, X_val, Y_val, X_test, Y_test = self.splitter.temporal_split(X, Y, 0.70, 0.15)

        # 3. Hyperparameter Search setup
        if param_grid is None:
            if model_type in ("random_forest", "xgboost"):
                param_grid = {"n_estimators": [50, 100], "max_depth": [5, 10]}
            else:
                param_grid = {"epochs": [10, 15], "lr": [0.001, 0.005], "hidden_dim": [32]}

        def train_builder(p, x_tr, y_tr):
            if model_type == "random_forest":
                return ClimateModelTrainer.train_random_forest(p, x_tr, y_tr)
            elif model_type == "xgboost":
                return ClimateModelTrainer.train_xgboost(p, x_tr, y_tr)
            else:
                p_copy = dict(p)
                p_copy["model_type"] = model_type
                return ClimateModelTrainer.train_pytorch_model(p_copy, x_tr, y_tr)

        tuner = HyperparameterTuner(mode="grid", max_evals=4)
        best_params, best_score, trial_logs = tuner.search(
            X_train, Y_train, X_val, Y_val, param_grid, train_builder, ClimateModelTrainer.predict
        )

        # 4. Cross-Validation execution
        cv = TimeSplitCrossValidator(n_splits=3)
        cv_scores = cv.validate(
            X_train, Y_train,
            lambda x_tr, y_tr: train_builder(best_params, x_tr, y_tr),
            ClimateModelTrainer.predict,
            target_names=target_names
        )

        # 5. Train Final Model on combined Train + Validation set
        X_train_full = np.vstack([X_train, X_val])
        Y_train_full = np.vstack([Y_train, Y_val])
        final_model = train_builder(best_params, X_train_full, Y_train_full)

        # Calculate Training Execution Time
        training_duration = round(time.time() - start_time, 3)

        # 6. Evaluate on Held-Out Test Set (RMSE, MAE, R², MAPE)
        Y_test_pred = ClimateModelTrainer.predict(final_model, X_test)
        metrics = self.evaluator.evaluate_predictions(Y_test, Y_test_pred, target_names=target_names)

        # 7. Model Promotion and Serialization
        promoted = metrics["overall"]["r2"] >= 0.0  # Quality threshold check
        retrain_status = {
            "status": "SUCCESS",
            "promoted": promoted,
            "test_rmse": metrics["overall"]["rmse"],
            "test_r2": metrics["overall"]["r2"],
            "training_time_seconds": training_duration
        }

        saved_path = self.model_store.save_model(
            model=final_model,
            model_name=model_name,
            model_type=model_type,
            metrics=metrics["overall"],
            hyperparameters=best_params,
            version=version,
            training_time_seconds=training_duration,
            dataset_info=dataset_info,
            set_active=promoted
        )

        # 8. Generate Reports
        md_path, json_path = self.report_gen.generate_report(
            model_name=model_name,
            metrics=metrics,
            cv_scores=cv_scores,
            best_params=best_params,
            retrain_status=retrain_status
        )

        return {
            "status": "SUCCESS",
            "model_name": model_name,
            "model_type": model_type,
            "version": version,
            "saved_path": saved_path,
            "metrics": metrics,
            "cv_scores": cv_scores,
            "best_params": best_params,
            "training_time_seconds": training_duration,
            "dataset_info": dataset_info,
            "report_md": md_path,
            "report_json": json_path
        }

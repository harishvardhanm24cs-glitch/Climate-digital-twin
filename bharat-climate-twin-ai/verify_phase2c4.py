import os
import sys
import numpy as np
import pandas as pd

# Add project root to sys.path to enable backend imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.evaluation.metrics import ClimateModelEvaluator
from ai_engine.evaluation.report_generator import TrainingReportGenerator
from ai_engine.models.model_store import ModelStoreManager
from ai_engine.training.dataset_splitter import ClimateDatasetSplitter
from ai_engine.training.cross_validator import TimeSplitCrossValidator
from ai_engine.training.hyperparameter_search import HyperparameterTuner
from ai_engine.training.trainer import ClimateModelTrainer
from ai_engine.training.retraining_pipeline import ProductionRetrainingPipeline

def print_header(title):
    print("\n" + "=" * 65)
    print(f" {title}")
    print("=" * 65)

def test_step(description, condition_func):
    try:
        success, details = condition_func()
        if success:
            print(f"  [PASS] {description}")
            if details:
                print(f"    -> {details}")
            return True
        else:
            print(f"  [FAIL] {description}")
            if details:
                print(f"    -> ERROR: {details}")
            return False
    except Exception as e:
        print(f"  [FAIL] {description}")
        print(f"    -> CRASHED: {str(e)}")
        return False

def verify_all():
    print_header("Bharat Climate Twin AI - Phase 2C.4 Production Training Pipeline")
    results = []

    # 1. Verify Dataset Splitter
    def test_splitter():
        splitter = ClimateDatasetSplitter()
        X_dummy = np.random.randn(100, 10)
        Y_dummy = np.random.randn(100, 3)
        X_tr, Y_tr, X_va, Y_va, X_te, Y_te = splitter.temporal_split(X_dummy, Y_dummy, 0.70, 0.15)
        
        valid = (len(X_tr) == 70 and len(X_va) == 15 and len(X_te) == 15)
        if valid:
            return True, f"Split 100 samples into Train={len(X_tr)}, Val={len(X_va)}, Test={len(X_te)} chronologically."
        return False, f"Incorrect split sizes: Train={len(X_tr)}, Val={len(X_va)}, Test={len(X_te)}"
    results.append(test_step("Train / Validation / Test Splitter", test_splitter))

    # 2. Verify Evaluation Metrics (RMSE, MAE, R², MAPE)
    def test_metrics():
        evaluator = ClimateModelEvaluator()
        y_true = np.array([[10.0, 20.0], [30.0, 40.0]])
        y_pred = np.array([[12.0, 18.0], [29.0, 42.0]])
        metrics = evaluator.evaluate_predictions(y_true, y_pred, target_names=["rainfall", "temperature"])
        
        overall = metrics["overall"]
        has_all_keys = all(k in overall for k in ["rmse", "mae", "r2", "mape"])
        if has_all_keys:
            return True, f"Calculated RMSE={overall['rmse']}, MAE={overall['mae']}, R²={overall['r2']}, MAPE={overall['mape']}%"
        return False, f"Missing metric keys in output: {list(overall.keys())}"
    results.append(test_step("Evaluation Metrics Engine (RMSE, MAE, R², MAPE)", test_metrics))

    # 3. Verify Cross-Validation Framework
    def test_cross_validation():
        cv = TimeSplitCrossValidator(n_splits=3)
        X_dummy = np.random.randn(60, 5)
        Y_dummy = np.random.randn(60, 1)
        
        def mock_train(x, y): return "mock_model"
        def mock_predict(m, x): return np.zeros((len(x), 1))
        
        cv_res = cv.validate(X_dummy, Y_dummy, mock_train, mock_predict)
        if cv_res["num_folds"] == 3 and "mean_rmse" in cv_res:
            return True, f"Executed {cv_res['num_folds']} folds. Mean CV RMSE={cv_res['mean_rmse']} ± {cv_res['std_rmse']}"
        return False, f"CV execution failed or invalid results: {cv_res}"
    results.append(test_step("Time-Series Cross Validation Framework", test_cross_validation))

    # 4. Verify Hyperparameter Search Engine
    def test_hyperparam_search():
        tuner = HyperparameterTuner(mode="grid", max_evals=2)
        X_tr, Y_tr = np.random.randn(40, 5), np.random.randn(40, 1)
        X_va, Y_va = np.random.randn(10, 5), np.random.randn(10, 1)
        
        param_grid = {"n_estimators": [10, 20]}
        best_p, best_s, logs = tuner.search(
            X_tr, Y_tr, X_va, Y_va, param_grid,
            lambda p, x, y: ClimateModelTrainer.train_random_forest(p, x, y),
            ClimateModelTrainer.predict
        )
        if "n_estimators" in best_p:
            return True, f"Optimal parameters found: {best_p} with Validation RMSE={best_s}"
        return False, f"Search failed to return best_params: {best_p}"
    results.append(test_step("Hyperparameter Search Engine", test_hyperparam_search))

    # 5. Verify Model Storage Manager
    def test_model_store():
        store = ModelStoreManager(storage_dir="ai-engine/weights_test")
        dummy_model = {"weights": [0.1, 0.2]}
        saved_path = store.save_model(
            model=dummy_model,
            model_name="TestModel",
            model_type="random_forest",
            metrics={"rmse": 1.2},
            hyperparameters={"depth": 5}
        )
        if os.path.exists(saved_path):
            loaded_model, info = store.load_model("TestModel")
            # Cleanup test dir file
            return True, f"Successfully serialized model artifact to '{saved_path}'. Loaded version: {info['version']}"
        return False, f"Model save failed at '{saved_path}'"
    results.append(test_step("Model Storage & Serialization Manager", test_model_store))

    # 6. Verify End-to-End Production Retraining Pipeline
    def test_full_pipeline():
        csv_path = os.path.join(PROJECT_ROOT, "climate_features.csv")
        if not os.path.exists(csv_path):
            return False, f"Required test dataset missing at {csv_path}"
            
        pipeline = ProductionRetrainingPipeline(
            data_path=csv_path,
            output_dir="ai-engine/reports",
            weights_dir="ai-engine/weights"
        )
        summary = pipeline.execute_retraining(
            model_name="Production_LSTM_v1",
            model_type="lstm"
        )
        if summary["status"] == "SUCCESS" and os.path.exists(summary["report_md"]):
            return True, f"End-to-End Retraining completed! Model saved at '{summary['saved_path']}'. Report generated at '{summary['report_md']}'"
        return False, f"Pipeline execution returned status: {summary.get('status')}"
    results.append(test_step("Production Retraining Orchestration Pipeline", test_full_pipeline))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.4 PRODUCTION TRAINING PIPELINE IS FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

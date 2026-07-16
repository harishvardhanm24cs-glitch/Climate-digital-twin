import os
import sys
import numpy as np

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.models.registry import ClimateModelRegistry
from ai_engine.models.model_store import ModelStoreManager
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
    print_header("Bharat Climate Twin AI - Phase 2C.5 Model Registry Verification")
    results = []
    
    test_weights_dir = "ai-engine/weights_registry_test"
    os.makedirs(test_weights_dir, exist_ok=True)
    registry = ClimateModelRegistry(registry_dir=test_weights_dir)

    # 1. Test Version Metadata Registration (Version, Metrics, Dataset Hash, Hyperparams, Training Time)
    def test_version_registration():
        entry = registry.register_version(
            model_name="Climate_LSTM",
            version="v1.0.0",
            model_type="lstm",
            file_path=os.path.join(test_weights_dir, "model_v1.pt"),
            metrics={"rmse": 1.5, "r2": 0.90, "mae": 1.2, "mape": 5.0},
            hyperparameters={"lr": 0.001, "epochs": 10},
            training_time_seconds=12.45,
            dataset_info={"dataset_path": "climate_features.csv", "dataset_hash": "a1b2c3d4", "num_samples": 3637},
            set_active=True
        )
        valid = (
            entry["version"] == "v1.0.0" and
            entry["training_time_seconds"] == 12.45 and
            entry["dataset_info"]["dataset_hash"] == "a1b2c3d4"
        )
        if valid:
            return True, f"Registered v1.0.0 with Training Time={entry['training_time_seconds']}s and Dataset Hash={entry['dataset_info']['dataset_hash']}"
        return False, f"Registration verification failed: {entry}"
    results.append(test_step("Version & Metadata Registration (Metrics, Provenance, Duration)", test_version_registration))

    # 2. Test Active Model Retrieval & Pointer Update
    def test_active_model():
        registry.register_version(
            model_name="Climate_LSTM",
            version="v1.1.0",
            model_type="lstm",
            file_path=os.path.join(test_weights_dir, "model_v1_1.pt"),
            metrics={"rmse": 1.1, "r2": 0.94, "mae": 0.9, "mape": 3.8},
            hyperparameters={"lr": 0.0005, "epochs": 15},
            training_time_seconds=18.2,
            dataset_info={"dataset_path": "climate_features.csv", "dataset_hash": "a1b2c3d4", "num_samples": 3637},
            set_active=True
        )
        active_ver, info = registry.get_active_model("Climate_LSTM")
        if active_ver == "v1.1.0" and info["metrics"]["rmse"] == 1.1:
            return True, f"Active model successfully resolved to '{active_ver}' (RMSE={info['metrics']['rmse']})"
        return False, f"Active model check failed. Resolved: '{active_ver}'"
    results.append(test_step("Active Model Pointer Resolution & Promotion", test_active_model))

    # 3. Test Best Model Auto-Discovery
    def test_best_model():
        # Register v0.9.0 with higher RMSE (worse performance)
        registry.register_version(
            model_name="Climate_LSTM",
            version="v0.9.0",
            model_type="lstm",
            file_path=os.path.join(test_weights_dir, "model_v0_9.pt"),
            metrics={"rmse": 2.8, "r2": 0.75, "mae": 2.1, "mape": 12.0},
            hyperparameters={"lr": 0.01, "epochs": 5},
            training_time_seconds=6.1
        )
        best_ver, best_info = registry.get_best_model("Climate_LSTM", metric="rmse", mode="min")
        if best_ver == "v1.1.0" and best_info["metrics"]["rmse"] == 1.1:
            return True, f"Best model identified as '{best_ver}' with lowest RMSE={best_info['metrics']['rmse']}"
        return False, f"Best model discovery returned: '{best_ver}'"
    results.append(test_step("Best Model Selection (RMSE / Metric Auto-Ranking)", test_best_model))

    # 4. Test Operational Rollback Support
    def test_rollback():
        # Active is v1.1.0. Rollback to v1.0.0
        rolled_entry = registry.rollback("Climate_LSTM", target_version="v1.0.0")
        active_ver, info = registry.get_active_model("Climate_LSTM")
        if active_ver == "v1.0.0" and rolled_entry["version"] == "v1.0.0":
            return True, f"Successfully rolled back active model pointer to '{active_ver}'"
        return False, f"Rollback failed. Active pointer is '{active_ver}'"
    results.append(test_step("Operational Rollback Support", test_rollback))

    # 5. Test Integration with Production Retraining Pipeline
    def test_pipeline_integration():
        csv_path = os.path.join(PROJECT_ROOT, "climate_features.csv")
        pipeline = ProductionRetrainingPipeline(
            data_path=csv_path,
            output_dir="ai-engine/reports",
            weights_dir=test_weights_dir
        )
        summary = pipeline.execute_retraining(
            model_name="Registry_Integrated_LSTM",
            model_type="lstm",
            version="v2.0.0"
        )
        active_ver, info = registry.get_active_model("Registry_Integrated_LSTM")
        if summary["status"] == "SUCCESS" and active_ver == "v2.0.0" and info["training_time_seconds"] > 0:
            return True, f"Pipeline retrained and registered '{active_ver}' with execution time={info['training_time_seconds']}s and dataset hash={info['dataset_info']['dataset_hash']}"
        return False, f"Pipeline integration check failed: {summary}"
    results.append(test_step("Production Retraining & Registry Lifecycle Integration", test_pipeline_integration))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.5 MODEL REGISTRY IS FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

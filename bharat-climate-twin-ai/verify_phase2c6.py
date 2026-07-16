import os
import sys
import datetime

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.services.prediction_service import DigitalTwinPredictionService
from backend.routes.prediction_routes import get_grid_forecast, run_scenario_prediction, run_batch_prediction
from backend.schemas.prediction_schemas import PredictionRequest, BatchPredictionRequest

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
    print_header("Bharat Climate Twin AI - Phase 2C.6 Prediction Service Verification")
    results = []

    class MockRepo:
        def get_state(self, g_id, dt): return None
    mock_service = DigitalTwinPredictionService(None, MockRepo())

    # 1. Test Digital Twin Prediction Service Bridge
    def test_service_bridge():
        res = mock_service.predict_for_grid("IN_GRID_1300_8025", datetime.date(2026, 6, 27))
        valid = (res.grid_id == "IN_GRID_1300_8025" and len(res.horizons) == 4)
        if valid:
            return True, f"Service generated {len(res.horizons)} horizon forecasts for {res.grid_id}. Model: {res.model_name} v{res.model_version}"
        return False, f"Service bridge check failed: {res}"
    results.append(test_step("Digital Twin to AI Prediction Service Bridge", test_service_bridge))

    # 2. Test Route GET /predict/{grid_id} Function
    def test_get_forecast_endpoint():
        res = get_grid_forecast("IN_GRID_1300_8025", datetime.date(2026, 6, 27), service=mock_service)
        if res and len(res.horizons) == 4:
            return True, f"Successfully executed route function. Returned {len(res.horizons)} horizons (1d, 3d, 7d, 30d)."
        return False, f"GET endpoint function failed: {res}"
    results.append(test_step("FastAPI GET /predict/{grid_id} Route Handler", test_get_forecast_endpoint))

    # 3. Test Route POST /predict Scenario Function
    def test_post_scenario_endpoint():
        req = PredictionRequest(
            grid_id="IN_GRID_1300_8025",
            date=datetime.date(2026, 6, 27),
            features={"max_temperature": 38.5, "rainfall_trend": 5.0}
        )
        res = run_scenario_prediction(req, service=mock_service)
        if res and len(res.horizons) > 0:
            h1 = res.horizons[0]
            return True, f"Successfully executed scenario handler for 1-day horizon: Max Temp={h1.predicted_max_temperature}°C"
        return False, f"POST endpoint function failed: {res}"
    results.append(test_step("FastAPI POST /predict Scenario Route Handler", test_post_scenario_endpoint))

    # 4. Test Route POST /predict/batch Multi-Grid Function
    def test_post_batch_endpoint():
        req = BatchPredictionRequest(
            grid_ids=["IN_GRID_1300_8025", "IN_GRID_1300_8050"],
            date=datetime.date(2026, 6, 27)
        )
        res = run_batch_prediction(req, service=mock_service)
        if res and len(res.predictions) == 2:
            return True, f"Successfully executed batch handler. Returned predictions for {len(res.predictions)} grid cells."
        return False, f"Batch endpoint function failed: {res}"
    results.append(test_step("FastAPI POST /predict/batch Multi-Grid Route Handler", test_post_batch_endpoint))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.6 PREDICTION SERVICE IS FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

import os
import sys
import datetime

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.intelligence.explainability import ClimateExplainabilityEngine
from backend.services.prediction_service import DigitalTwinPredictionService
from backend.routes.prediction_routes import get_grid_forecast, run_scenario_prediction
from backend.schemas.prediction_schemas import PredictionRequest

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
    print_header("Bharat Climate Twin AI - Phase 2C.7 Explainable AI (XAI) Verification")
    results = []
    xai = ClimateExplainabilityEngine()

    # 1. Test Confidence Estimation Decay Curve
    def test_confidence_decay():
        c1 = xai.compute_confidence(1)
        c7 = xai.compute_confidence(7)
        c30 = xai.compute_confidence(30)
        valid = (c1 > c7 > c30 and 65.0 <= c30 <= 98.0)
        if valid:
            return True, f"Confidence decay verified: 1-day={c1}%, 7-day={c7}%, 30-day={c30}%"
        return False, f"Invalid confidence decay: 1d={c1}, 7d={c7}, 30d={c30}"
    results.append(test_step("Horizon-Decayed Confidence Estimation Engine", test_confidence_decay))

    # 2. Test Feature Attribution & Friendly Name Mapping
    def test_factor_mapping():
        dummy_feats = {
            "max_temperature": 36.5,
            "temperature_trend": 2.1,
            "rainfall_roll_avg_7d": 45.0,
            "season": "Monsoon"
        }
        main_factors, attributions = xai.explain_forecast(dummy_feats, 32.0, 36.5, horizon_days=1)
        valid = (len(main_factors) == 3 and isinstance(attributions, dict))
        if valid:
            return True, f"Extracted Top Factors: {main_factors}. Attributions count={len(attributions)}"
        return False, f"Factor mapping check failed: {main_factors}"
    results.append(test_step("SHAP / Feature Attribution & Friendly Factor Mapper", test_factor_mapping))

    # 3. Test Prediction Service XAI Payload Enrichment
    class MockRepo:
        def get_state(self, g_id, dt): return None
    mock_service = DigitalTwinPredictionService(None, MockRepo())

    def test_service_xai_payload():
        res = mock_service.predict_for_grid("IN_GRID_1300_8025", datetime.date(2026, 6, 27))
        h1 = res.horizons[0]
        valid = (
            hasattr(h1, "confidence_percentage") and
            hasattr(h1, "main_factors") and
            len(h1.main_factors) > 0 and
            isinstance(h1.confidence_percentage, float)
        )
        if valid:
            return True, f"Forecast enriched! 1-Day Horizon: Rain={h1.predicted_rainfall}mm, Confidence={h1.confidence_percentage}%, Factors={h1.main_factors}"
        return False, f"XAI payload enrichment missing expected attributes on horizon: {h1}"
    results.append(test_step("Prediction Service XAI Payload Enrichment", test_service_xai_payload))

    # 4. Test FastAPI Route Handler XAI Verification
    def test_route_handler_xai():
        req = PredictionRequest(
            grid_id="IN_GRID_1300_8025",
            date=datetime.date(2026, 6, 27),
            features={"max_temperature": 39.0, "rainfall_7day_avg": 50.0}
        )
        res = run_scenario_prediction(req, service=mock_service)
        h1 = res.horizons[0]
        valid = (h1.confidence_percentage > 0 and len(h1.main_factors) == 3)
        if valid:
            return True, f"HTTP Route handler returns valid XAI payload: Confidence={h1.confidence_percentage}%, Main Factors={h1.main_factors}"
        return False, f"Route handler check failed: {res}"
    results.append(test_step("FastAPI Route Handler XAI Response Validation", test_route_handler_xai))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.7 EXPLAINABLE AI IS FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

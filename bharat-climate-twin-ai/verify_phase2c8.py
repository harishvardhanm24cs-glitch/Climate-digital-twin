import os
import sys
import datetime

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.intelligence.confidence_engine import ClimateConfidenceEngine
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
    print_header("Bharat Climate Twin AI - Phase 2C.8 Confidence Engine Verification")
    results = []
    engine = ClimateConfidenceEngine()

    # 1. Test Uncertainty Standard Error Quantification
    def test_uncertainty_quant():
        u_rain_1d = engine.calculate_uncertainty("rainfall", 1)
        u_rain_30d = engine.calculate_uncertainty("rainfall", 30)
        u_temp_1d = engine.calculate_uncertainty("max_temperature", 1)
        
        valid = (u_rain_30d > u_rain_1d > 0.0 and u_temp_1d > 0.0)
        if valid:
            return True, f"Quantified standard error uncertainties: Rain 1d=±{u_rain_1d}mm, 30d=±{u_rain_30d}mm; Temp 1d=±{u_temp_1d}°C"
        return False, f"Uncertainty calculation failed: 1d={u_rain_1d}, 30d={u_rain_30d}"
    results.append(test_step("Standard Error Uncertainty Quantification Engine", test_uncertainty_quant))

    # 2. Test 95% Prediction Interval Calculations
    def test_interval_bounds():
        interval = engine.compute_prediction_interval(point_estimate=34.8, uncertainty=1.2, is_non_negative=False)
        rain_interval = engine.compute_prediction_interval(point_estimate=2.0, uncertainty=3.0, is_non_negative=True)
        
        valid = (
            interval["lower"] <= 34.8 <= interval["upper"] and
            rain_interval["lower"] == 0.0 and
            rain_interval["upper"] > 2.0
        )
        if valid:
            return True, f"Computed 95% Intervals: Temp=[{interval['lower']}°C, {interval['upper']}°C]; Rain=[{rain_interval['lower']}mm, {rain_interval['upper']}mm]"
        return False, f"Interval calculation check failed: Temp={interval}, Rain={rain_interval}"
    results.append(test_step("95% Scientific Prediction Interval Bounds Calculation", test_interval_bounds))

    # 3. Test Prediction Service Scientific Enrichment
    class MockRepo:
        def get_state(self, g_id, dt): return None
    mock_service = DigitalTwinPredictionService(None, MockRepo())

    def test_service_scientific_payload():
        res = mock_service.predict_for_grid("IN_GRID_1300_8025", datetime.date(2026, 6, 27))
        h1 = res.horizons[0]
        valid = (
            hasattr(h1, "rainfall_uncertainty") and
            hasattr(h1, "rainfall_interval") and
            hasattr(h1, "max_temperature_interval") and
            h1.max_temperature_interval.lower <= h1.predicted_max_temperature <= h1.max_temperature_interval.upper
        )
        if valid:
            return True, f"Forecast Enriched! Max Temp={h1.predicted_max_temperature}°C ± {h1.max_temperature_uncertainty}°C (95% CI: [{h1.max_temperature_interval.lower}°C, {h1.max_temperature_interval.upper}°C])"
        return False, f"Scientific payload enrichment missing expected attributes: {h1}"
    results.append(test_step("Prediction Service Scientific Payload Enrichment", test_service_scientific_payload))

    # 4. Test FastAPI Route Handler Scientific Response
    def test_route_handler_scientific():
        req = PredictionRequest(
            grid_id="IN_GRID_1300_8025",
            date=datetime.date(2026, 6, 27),
            features={"max_temperature": 39.0}
        )
        res = run_scenario_prediction(req, service=mock_service)
        h1 = res.horizons[0]
        valid = (
            h1.rainfall_interval.lower >= 0.0 and
            h1.confidence_percentage > 0.0 and
            h1.max_temperature_uncertainty > 0.0
        )
        if valid:
            return True, f"HTTP Route Handler returns verified scientific payload! Horizon 1d: Confidence={h1.confidence_percentage}%, Rain CI=[{h1.rainfall_interval.lower}, {h1.rainfall_interval.upper}] mm"
        return False, f"Route handler check failed: {res}"
    results.append(test_step("FastAPI Route Handler Scientific Payload Validation", test_route_handler_scientific))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.8 CONFIDENCE ENGINE IS FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

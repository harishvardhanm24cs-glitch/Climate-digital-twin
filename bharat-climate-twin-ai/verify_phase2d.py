import os
import sys
import datetime
import numpy as np

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_pipeline.fusion.fusion_engine import MultiSourceDataFusionEngine
from climate_twin_core.geospatial.interpolation import SpatialInterpolationEngine
from ai_engine.prediction.ensemble_engine import EnsembleForecastEngine
from ai_engine.monitoring.drift_detector import ClimateDriftDetector
from backend.services.prediction_service import DigitalTwinPredictionService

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
    print_header("Bharat Climate Twin AI - Phase 2D Space-Grade Extensions Verification")
    results = []

    # 1. Test Multi-Source Data Fusion Engine
    def test_data_fusion():
        fusion = MultiSourceDataFusionEngine()
        base = {"rainfall": 10.0, "max_temperature": 34.0}
        aws = {"rainfall": 12.0, "temperature": 35.0}
        fused, q_score = fusion.fuse_grid_observations("GRID_001", base, aws_observation=aws)
        
        valid = (0.0 <= q_score <= 1.0 and "insat_ir_brightness_temp" in fused and fused["aws_station_sync"] == 1.0)
        if valid:
            return True, f"Fused IMD, INSAT, MOSDAC, AWS feeds. Data Quality Score={q_score}"
        return False, f"Data fusion check failed: {fused}"
    results.append(test_step("Module 1: Multi-Source Data Fusion Engine (IMD+INSAT+MOSDAC+AWS)", test_data_fusion))

    # 2. Test Spatial Interpolation Engine (IDW Mesh)
    def test_spatial_interpolation():
        interp = SpatialInterpolationEngine(power=2.0)
        stations = [
            {"latitude": 13.0, "longitude": 80.0, "temp": 30.0},
            {"latitude": 14.0, "longitude": 80.0, "temp": 40.0}
        ]
        val = interp.idw_interpolate_point(13.5, 80.0, stations, value_key="temp")
        valid = (29.0 <= val <= 41.0 and val == 35.0)
        if valid:
            return True, f"Interpolated IDW spatial centroid temperature={val}°C from station observations."
        return False, f"Spatial interpolation failed: {val}"
    results.append(test_step("Module 2: Spatial Interpolation Engine (IDW Mesh Generation)", test_spatial_interpolation))

    # 3. Test Adaptive Ensemble Forecasting Engine
    def test_ensemble_forecast():
        ensemble = EnsembleForecastEngine(weights_path="ai-engine/weights/")
        features = {"rainfall": 15.0, "max_temperature": 35.0, "min_temperature": 22.0, "season": "Monsoon"}
        preds = ensemble.run_ensemble_forecast("IN_GRID_1300_8025", features, datetime.date(2026, 6, 27))
        
        valid = (len(preds) == 4 and "ensemble_weights" in preds[0])
        if valid:
            weights = preds[0]["ensemble_weights"]
            return True, f"Multi-model stacking ensemble executed! 1-Day Horizon Rain={preds[0]['predicted_rainfall']}mm. Model Weights={weights}"
        return False, f"Ensemble forecast check failed: {preds}"
    results.append(test_step("Module 3: Adaptive Ensemble Forecasting Engine (Multi-Model Stacking)", test_ensemble_forecast))

    # 4. Test Covariate Shift & Drift Detector
    def test_drift_detector():
        detector = ClimateDriftDetector(reference_data_path="climate_features.csv")
        sample_batch = [
            {"monthly_rainfall": 500.0, "monthly_temperature": 48.0} for _ in range(20)
        ]
        drift_res = detector.detect_drift(sample_batch)
        valid = ("status" in drift_res and "retrain_recommended" in drift_res)
        if valid:
            return True, f"Drift Analysis Status='{drift_res['status']}'. Retrain Recommended={drift_res['retrain_recommended']}"
        return False, f"Drift detector check failed: {drift_res}"
    results.append(test_step("Module 4: Covariate Shift & Concept Drift Detector (KS/PSI Alerts)", test_drift_detector))

    # 5. Test Climate Confidence Map Payload Integration
    class MockRepo:
        def get_state(self, g_id, dt): return None
    mock_service = DigitalTwinPredictionService(None, MockRepo())

    def test_confidence_map_payload():
        res = mock_service.predict_for_grid("IN_GRID_1300_8025", datetime.date(2026, 6, 27), use_ensemble=True)
        valid = (res.data_quality_score > 0.0 and res.model_name == "Space_Ensemble_Stacking_v1")
        if valid:
            return True, f"Climate Confidence Map response verified! Data Quality Score={res.data_quality_score}, Model={res.model_name}"
        return False, f"Confidence map payload check failed: {res}"
    results.append(test_step("Module 5: Climate Confidence Map Payload & Space Service Integration", test_confidence_map_payload))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2D SPACE-GRADE EXTENSIONS ARE FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

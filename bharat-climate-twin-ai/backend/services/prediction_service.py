import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_snapshot import StateSnapshot

from data_pipeline.fusion.fusion_engine import MultiSourceDataFusionEngine
from ai_engine.intelligence.intelligence_config import ClimateIntelligenceConfig
from ai_engine.intelligence.intelligence_engine import ClimateIntelligenceEngine
from ai_engine.intelligence.explainability import ClimateExplainabilityEngine
from ai_engine.intelligence.confidence_engine import ClimateConfidenceEngine
from ai_engine.intelligence.anomaly_engine import ClimateAnomalyEngine
from ai_engine.intelligence.decision_support import DecisionSupportEngine
from ai_engine.prediction.forecast_engine import AIForecastEngine
from ai_engine.prediction.ensemble_engine import EnsembleForecastEngine
from ai_engine.models.registry import ClimateModelRegistry

from backend.schemas.prediction_schemas import PredictionResponse, HorizonForecast, PredictionInterval, RecommendationItem

class DigitalTwinPredictionService:
    """
    Space-Grade Operational Prediction Service.
    Integrates Multi-Source Data Fusion (IMD, INSAT, MOSDAC, AWS), Ensemble Forecasting, Model Registry,
    Explainable AI Engine, Scientific Confidence Engine, Climate Anomaly Engine, and Decision Support Engine.
    """
    def __init__(self, state_manager: StateManager, state_repo: StateRepository):
        self.state_manager = state_manager
        self.state_repo = state_repo
        
        # Initialize Core Space-Grade Intelligence Services
        self.fusion_engine = MultiSourceDataFusionEngine()
        self.intel_config = ClimateIntelligenceConfig()
        self.intel_engine = ClimateIntelligenceEngine(self.intel_config)
        self.xai_engine = ClimateExplainabilityEngine()
        self.confidence_engine = ClimateConfidenceEngine()
        self.anomaly_engine = ClimateAnomalyEngine()
        self.decision_engine = DecisionSupportEngine()
        
        weights_path = "ai-engine/weights/"
        forecast_config = {
            "model_name": "LSTM_Forecast_v1",
            "model_type": "lstm",
            "weights_path": weights_path,
            "prediction_horizons": [1, 3, 7, 30]
        }
        self.forecast_engine = AIForecastEngine(forecast_config)
        self.ensemble_engine = EnsembleForecastEngine(weights_path=weights_path)
        self.registry = ClimateModelRegistry(registry_dir=weights_path)

    def predict_for_grid(
        self,
        grid_id: str,
        target_date: Optional[datetime.date] = None,
        override_features: Optional[Dict[str, Any]] = None,
        use_ensemble: bool = True
    ) -> PredictionResponse:
        """
        Runs space-grade prediction pipeline: Data Fusion -> Intelligence Features -> Ensemble/Single Forecast -> XAI & Decision Support.
        """
        if target_date is None:
            target_date = datetime.date.today()

        # 1. Fetch StateSnapshot for grid_id
        snapshot = self.state_repo.get_state(grid_id, target_date)
        if not snapshot:
            snapshot = StateSnapshot(
                grid_id=grid_id,
                timestamp=datetime.datetime.combine(target_date, datetime.time.min),
                rainfall=0.0,
                max_temperature=30.0,
                min_temperature=20.0,
                risk_score=1.0,
                status="NORMAL",
                version=1,
                last_updated=datetime.datetime.utcnow()
            )

        lat, lon = 13.08, 80.27
        if hasattr(snapshot, "latitude") and hasattr(snapshot, "longitude") and snapshot.latitude is not None:
            lat, lon = snapshot.latitude, snapshot.longitude
        elif "_" in grid_id:
            try:
                parts = grid_id.split("_")
                if len(parts) >= 4:
                    lat = float(parts[-2]) / 100.0 if float(parts[-2]) > 90 else float(parts[-2])
                    lon = float(parts[-1]) / 100.0 if float(parts[-1]) > 180 else float(parts[-1])
            except Exception:
                pass

        # 2. Extract AI Features & Fuse Multi-Source Satellite/AWS Data Streams
        base_features = self.intel_engine.prepare_ai_features(snapshot, lat, lon)
        if override_features:
            base_features.update(override_features)

        fused_features, data_quality_score = self.fusion_engine.fuse_grid_observations(grid_id, base_features)

        # 3. Execute Forecast (Ensemble Multi-Model Stacking vs Single Model)
        if use_ensemble:
            raw_preds = self.ensemble_engine.run_ensemble_forecast(grid_id, fused_features, target_date)
            model_name_str = "Space_Ensemble_Stacking_v1"
        else:
            raw_preds = self.forecast_engine.run_forecast(grid_id, fused_features, target_date)
            model_name_str = self.forecast_engine.model_name

        # 4. Get active model info from registry
        active_ver, active_info = self.registry.get_active_model(self.forecast_engine.model_name)
        model_ver_str = active_ver if active_ver else "1.0.0"
        model_metrics = active_info.get("metrics") if active_info else None

        # 5. Format Enriched Space-Grade Response
        horizons_list = []
        for p in raw_preds:
            hz_days = p["horizon_days"]
            pred_rain = p["predicted_rainfall"]
            pred_max_temp = p["predicted_max_temperature"]
            pred_min_temp = p["predicted_min_temperature"]

            conf_percentage = self.xai_engine.compute_confidence(hz_days, model_metrics)
            main_factors, attributions = self.xai_engine.explain_forecast(
                fused_features, pred_rain, pred_max_temp, hz_days
            )

            rain_uncert = self.confidence_engine.calculate_uncertainty("rainfall", hz_days, model_metrics)
            max_temp_uncert = self.confidence_engine.calculate_uncertainty("max_temperature", hz_days, model_metrics)
            min_temp_uncert = self.confidence_engine.calculate_uncertainty("min_temperature", hz_days, model_metrics)

            rain_interval = self.confidence_engine.compute_prediction_interval(pred_rain, rain_uncert, is_non_negative=True)
            max_temp_interval = self.confidence_engine.compute_prediction_interval(pred_max_temp, max_temp_uncert)
            min_temp_interval = self.confidence_engine.compute_prediction_interval(pred_min_temp, min_temp_uncert)

            anomalies = self.anomaly_engine.detect_anomalies(
                fused_features, pred_rain, pred_max_temp, pred_min_temp, hz_days
            )

            raw_recs = self.decision_engine.generate_recommendations(
                fused_features, pred_rain, pred_max_temp, pred_min_temp, anomalies, hz_days
            )
            recommendations_list = [RecommendationItem(**r) for r in raw_recs]

            horizons_list.append(HorizonForecast(
                horizon_days=hz_days,
                target_date=p["target_date"],
                predicted_rainfall=pred_rain,
                rainfall_uncertainty=rain_uncert,
                rainfall_interval=PredictionInterval(**rain_interval),
                predicted_max_temperature=pred_max_temp,
                max_temperature_uncertainty=max_temp_uncert,
                max_temperature_interval=PredictionInterval(**max_temp_interval),
                predicted_min_temperature=pred_min_temp,
                min_temperature_uncertainty=min_temp_uncert,
                min_temperature_interval=PredictionInterval(**min_temp_interval),
                confidence_percentage=conf_percentage,
                main_factors=main_factors,
                factor_attributions=attributions,
                anomalies=anomalies,
                recommendations=recommendations_list
            ))

        return PredictionResponse(
            grid_id=grid_id,
            base_date=target_date.isoformat(),
            model_name=model_name_str,
            model_version=model_ver_str,
            data_quality_score=data_quality_score,
            horizons=horizons_list
        )

    def predict_batch(
        self,
        grid_ids: List[str],
        target_date: Optional[datetime.date] = None
    ) -> List[PredictionResponse]:
        """Runs multi-grid batch AI climate forecasting."""
        return [self.predict_for_grid(g_id, target_date) for g_id in grid_ids]

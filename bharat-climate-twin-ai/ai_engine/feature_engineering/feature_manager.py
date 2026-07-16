from typing import Dict, Any, Optional
from ai_engine.feature_engineering.feature_config import ClimateFeatureConfig
from ai_engine.feature_engineering.feature_repository import ClimateFeatureRepository
from ai_engine.feature_engineering.feature_engine import ClimateFeatureEngine
from ai_engine.feature_engineering.feature_logger import get_feature_logger

logger = get_feature_logger("feature_manager")

class ClimateFeatureManager:
    """
    Feature Manager Layer (Module 1).
    Coordinates execution of the feature engineering pipeline, handles dependency injection,
    and exposes normalized feature dataframes to downstream forecast engines.
    """
    def __init__(
        self,
        config: Optional[ClimateFeatureConfig] = None,
        repository: Optional[ClimateFeatureRepository] = None
    ):
        self.config = config or ClimateFeatureConfig()
        self.engine = ClimateFeatureEngine(config=self.config, repository=repository)
        logger.info(f"Initialized ClimateFeatureManager v{self.config.version}")

    def execute_feature_pipeline(self) -> Any:
        """Executes complete feature engineering workflow and exports dataset tensors."""
        logger.info("Executing Climate Feature Engineering pipeline...")
        snaps = self.engine.repository.get_intelligence_snapshots()
        df = self.engine.generate_features_dataframe(snaps)
        self.engine.statistics_engine.compute_statistics(df)
        self.engine.validator.validate_dataset(df)
        self.engine.serializer.serialize_dataset(df)
        logger.info(f"Feature pipeline complete. Dataset shape: {df.shape}")
        return df

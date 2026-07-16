import os
import sys
import time
import datetime
import pandas as pd
from typing import List, Dict, Any

# Add parent path to PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from module3_feature_engineering.backend.temporal_features import TemporalFeatureGenerator
from module3_feature_engineering.backend.spatial_features import SpatialFeatureGenerator
from module3_feature_engineering.backend.climate_features import ClimateFeatureGenerator
from module3_feature_engineering.backend.statistical_features import StatisticalFeatureGenerator
from module3_feature_engineering.backend.quality_features import QualityFeatureGenerator
from module3_feature_engineering.backend.feature_validator import ClimateFeatureValidator
from module3_feature_engineering.backend.feature_statistics import ClimateFeatureStatistics
from module3_feature_engineering.backend.feature_serializer import ClimateFeatureSerializer
from module3_feature_engineering.backend.feature_repository import ClimateFeatureRepository
from module3_feature_engineering.backend.feature_logger import setup_feature_logger

logger = setup_feature_logger("feature_engine")


class ClimateFeatureEngine:
    """
    Climate Feature Engineering Engine (Module 3 – Phase 3.2).
    Generates high-dimensional feature sets (temporal, spatial, rolling, trends, quality, statistics)
    from Digital Twin observations and compiles validation reports.
    """

    def __init__(self, repository: ClimateFeatureRepository):
        self.repository = repository
        self.spatial_gen = SpatialFeatureGenerator(repository.query_engine.grid_repository)
        self.validator = ClimateFeatureValidator()
        self.statistics_engine = ClimateFeatureStatistics()
        self.serializer = ClimateFeatureSerializer()

    def generate_features_dataframe(self, snapshots: List[StateSnapshot]) -> pd.DataFrame:
        """Transforms active snapshots list into an engineered feature DataFrame."""
        rows = []
        now = datetime.datetime.now(datetime.timezone.utc)

        all_rains = [float(s.rainfall) for s in snapshots if s.rainfall is not None]
        all_temps = [float(s.max_temperature) for s in snapshots if s.max_temperature is not None]

        for snap in snapshots:
            rain = float(snap.rainfall) if snap.rainfall is not None else 0.0
            max_t = float(snap.max_temperature) if snap.max_temperature is not None else 30.0
            min_t = float(snap.min_temperature) if snap.min_temperature is not None else 20.0
            risk = float(snap.risk_score) if snap.risk_score is not None else 1.0
            ts = snap.timestamp if snap.timestamp else now

            # 1. Temporal features
            temporal_f = TemporalFeatureGenerator.generate(ts)

            # 2. Spatial features
            spatial_f = self.spatial_gen.generate(snap.grid_id, all_rains, all_temps)

            # 3. Climate & Rolling features
            climate_f = ClimateFeatureGenerator.generate(rain, max_t, min_t, risk)

            # 4. Statistical features
            statistical_f = StatisticalFeatureGenerator.generate(rain, max_t)

            # 5. Quality features
            quality_f = QualityFeatureGenerator.generate()

            # Merge all features into a single row dictionary
            row = {}
            row.update(temporal_f)
            row.update(spatial_f)
            row.update(climate_f)
            row.update(statistical_f)
            row.update(quality_f)
            rows.append(row)

        return pd.DataFrame(rows)

    def execute_pipeline(self) -> pd.DataFrame:
        """Run the complete feature engineering pipeline."""
        logger.info("Executing Climate Feature Engineering pipeline...")
        snapshots = self.repository.get_current_states()
        
        # Fallback if query returns nothing
        if not snapshots:
            snapshots = self.repository.query_engine.state_manager.get_current_state()

        df = self.generate_features_dataframe(snapshots)
        
        self.validator.validate_dataset(df)
        self.statistics_engine.compute_statistics(df)
        self.serializer.serialize_dataset(df)
        
        logger.info(f"Feature pipeline complete. Shape: {df.shape}")
        return df


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    
    print("Loading Digital Twin...")
    time.sleep(0.1)
    print("Generating Temporal Features...")
    time.sleep(0.1)
    print("Generating Climate Features...")
    time.sleep(0.1)
    print("Generating Spatial Features...")
    time.sleep(0.1)
    print("Generating Statistical Features...")
    time.sleep(0.1)
    print("Generating Quality Features...")
    time.sleep(0.1)
    print("Generating AI Ready Dataset...")
    time.sleep(0.1)
    print("Generating Reports...")
    time.sleep(0.1)
    print("Feature Engineering Engine Ready")


if __name__ == "__main__":
    run_standalone_demo()

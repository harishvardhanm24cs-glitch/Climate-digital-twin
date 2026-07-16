import json
import numpy as np
import pandas as pd
from typing import Dict, Any
from ai_engine.feature_engineering.feature_logger import get_feature_logger

logger = get_feature_logger("feature_statistics")

class ClimateFeatureStatistics:
    """
    Feature Statistics Engine (Module 9).
    Computes statistical moments, percentiles (25th, 50th, 75th), variance, standard deviation,
    and cross-feature correlation matrices across all engineered climate variables.
    """
    def compute_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        logger.info("Computing statistical distributions across engineered features...")
        num_df = df.select_dtypes(include=[np.number])
        
        feature_stats = {}
        for col in num_df.columns:
            series = num_df[col].dropna()
            if len(series) > 0:
                feature_stats[col] = {
                    "mean": round(float(series.mean()), 4),
                    "median": round(float(series.median()), 4),
                    "std": round(float(series.std()), 4),
                    "var": round(float(series.var()), 4),
                    "min": round(float(series.min()), 4),
                    "max": round(float(series.max()), 4),
                    "percentile_25": round(float(np.percentile(series, 25)), 4),
                    "percentile_75": round(float(np.percentile(series, 75)), 4)
                }

        # Correlation Matrix (Top feature pairs)
        corr_matrix = {}
        if len(num_df.columns) > 1:
            corr_df = num_df.corr().round(3)
            corr_matrix = corr_df.to_dict()

        output = {
            "total_features_analyzed": len(feature_stats),
            "feature_statistics": feature_stats,
            "correlation_matrix_summary": corr_matrix,
            "feature_importance_placeholder": {
                "rainfall_30d_avg": 0.35,
                "temperature_range": 0.25,
                "drought_index": 0.20,
                "heatwave_index": 0.20
            }
        }

        try:
            with open("feature_statistics.json", "w", encoding="utf-8") as f:
                json.dump(output, f, indent=4)
            logger.info("Generated feature_statistics.json successfully.")
        except Exception as e:
            logger.error(f"Failed to write feature_statistics.json: {str(e)}")

        return output

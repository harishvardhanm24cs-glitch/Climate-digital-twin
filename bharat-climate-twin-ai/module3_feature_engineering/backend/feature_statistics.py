import json
import os
import pandas as pd
from typing import Dict, Any
from module3_feature_engineering.backend.feature_config import REPORTS_DIR

class ClimateFeatureStatistics:
    """
    Feature Statistics Analyzer (Module 3 – Phase 3.2).
    Generates statistics summaries and correlation matrices for engineered features.
    """

    def __init__(self, reports_dir: str = REPORTS_DIR):
        self.reports_dir = reports_dir

    def compute_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Compute descriptive parameters across features.
        """
        summary_stats = {}
        numeric_cols = df.select_dtypes(include=["number"]).columns
        
        for col in numeric_cols:
            summary_stats[col] = {
                "mean": round(float(df[col].mean()), 4),
                "std": round(float(df[col].std()), 4) if len(df) > 1 else 0.0,
                "min": round(float(df[col].min()), 4),
                "max": round(float(df[col].max()), 4)
            }

        stats_report = {
            "total_features_analyzed": len(df.columns),
            "total_records": len(df),
            "descriptive_statistics": summary_stats
        }

        # Save stats report
        os.makedirs(self.reports_dir, exist_ok=True)
        stats_path = os.path.join(self.reports_dir, "feature_statistics.json")
        with open(stats_path, "w", encoding="utf-8") as f:
            json.dump(stats_report, f, indent=4)

        return stats_report

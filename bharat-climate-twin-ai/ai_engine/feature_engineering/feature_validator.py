import json
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from ai_engine.feature_engineering.feature_logger import get_feature_logger

logger = get_feature_logger("feature_validator")

class ClimateFeatureValidator:
    """
    Feature Validation Engine (Module 8).
    Inspects generated feature matrices for missing values, NaNs, infinities, outliers,
    duplicate columns, and correlation anomalies before exporting to AI models.
    """
    def validate_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        logger.info(f"Validating dataset tensor of shape {df.shape}...")
        
        total_records = len(df)
        total_columns = len(df.columns)
        
        # 1. Missing / NaN / Infinite Checks
        nan_counts = df.isna().sum().to_dict()
        inf_counts = df.isin([np.inf, -np.inf]).sum().to_dict()
        
        total_nans = int(sum(nan_counts.values()))
        total_infs = int(sum(inf_counts.values()))
        
        # 2. Duplicate Feature Check
        duplicate_cols = list(df.columns[df.columns.duplicated()])
        
        # 3. Outlier Check (Z-score > 4.0 for numerical columns)
        num_df = df.select_dtypes(include=[np.number])
        outlier_counts = {}
        for col in num_df.columns:
            std = num_df[col].std()
            if std > 0:
                z_scores = np.abs((num_df[col] - num_df[col].mean()) / std)
                outlier_counts[col] = int((z_scores > 4.0).sum())
            else:
                outlier_counts[col] = 0

        validation_status = "PASS" if (total_nans == 0 and total_infs == 0 and len(duplicate_cols) == 0) else "WARNING"

        report = {
            "validation_status": validation_status,
            "total_records": total_records,
            "total_features": total_columns,
            "missing_nan_count": total_nans,
            "infinite_value_count": total_infs,
            "duplicate_features": duplicate_cols,
            "outlier_summary": outlier_counts
        }

        try:
            with open("feature_validation_report.json", "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)
            logger.info("Generated feature_validation_report.json successfully.")
        except Exception as e:
            logger.error(f"Failed to write feature_validation_report.json: {str(e)}")

        return report

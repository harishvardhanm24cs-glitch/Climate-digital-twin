import json
import os
import pandas as pd
from typing import Dict, Any
from module3_feature_engineering.backend.feature_config import REPORTS_DIR

class ClimateFeatureValidator:
    """
    Feature Validator (Module 3 – Phase 3.2).
    Ensures generated datasets conform to boundaries before AI training ingestion.
    """

    def __init__(self, reports_dir: str = REPORTS_DIR):
        self.reports_dir = reports_dir

    def validate_dataset(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate feature tensors and compile validation reports.
        """
        missing_count = int(df.isnull().sum().sum())
        shape = df.shape
        
        # Check boundary validation
        degraded = False
        if "max_temperature" in df.columns:
            overshoot = df[df["max_temperature"] > 55.0]
            if not overshoot.empty:
                degraded = True
                
        status = "FAIL" if degraded else "PASS"

        report = {
            "validation_status": status,
            "missing_nan_count": missing_count,
            "total_records": shape[0],
            "total_features": shape[1],
            "details": "Boundary constraints validated successfully." if status == "PASS" else "Found out of bound variables."
        }

        # Save validation report
        os.makedirs(self.reports_dir, exist_ok=True)
        report_path = os.path.join(self.reports_dir, "feature_validation_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)

        return report

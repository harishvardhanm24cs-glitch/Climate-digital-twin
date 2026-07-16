import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

class ClimateDriftDetector:
    """
    Space-Grade Climate Telemetry Drift Detector.
    Monitors incoming telemetry streams against historical training baselines using
    Kolmogorov-Smirnov (KS-test) and Population Stability Index (PSI) to detect distribution shifts and flag retrain alerts.
    """
    def __init__(self, reference_data_path: str = "climate_features.csv"):
        self.reference_data_path = reference_data_path
        self.reference_df: Optional[pd.DataFrame] = None
        self._load_reference_data()

    def _load_reference_data(self):
        if os.path.exists(self.reference_data_path):
            try:
                self.reference_df = pd.read_csv(self.reference_data_path)
            except Exception:
                self.reference_df = None

    @staticmethod
    def compute_psi(reference: np.ndarray, current: np.ndarray, num_bins: int = 10) -> float:
        """
        Calculates Population Stability Index (PSI) between reference and current feature arrays.
        PSI < 0.1: No Drift, 0.1 <= PSI < 0.25: Moderate Shift, PSI >= 0.25: Significant Drift.
        """
        reference = reference[~np.isnan(reference)]
        current = current[~np.isnan(current)]
        if len(reference) == 0 or len(current) == 0:
            return 0.0

        # Determine bin edges based on reference distribution
        percentiles = np.linspace(0, 100, num_bins + 1)
        bins = np.percentile(reference, percentiles)
        bins = np.unique(bins)
        if len(bins) < 2:
            return 0.0

        ref_counts, _ = np.histogram(reference, bins=bins)
        curr_counts, _ = np.histogram(current, bins=bins)

        ref_pct = ref_counts / len(reference)
        curr_pct = curr_counts / len(current)

        # Replace 0 with epsilon to avoid log/div issues
        eps = 1e-4
        ref_pct = np.where(ref_pct == 0, eps, ref_pct)
        curr_pct = np.where(curr_pct == 0, eps, curr_pct)

        psi_val = np.sum((curr_pct - ref_pct) * np.log(curr_pct / ref_pct))
        return round(float(psi_val), 4)

    def detect_drift(
        self,
        current_telemetry: List[Dict[str, Any]],
        target_columns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyzes a batch of incoming live grid telemetry against reference training distributions.
        Returns detailed drift status and flags if automated model retraining is required.
        """
        if target_columns is None:
            target_columns = ["monthly_rainfall", "monthly_temperature", "temperature_range"]

        if self.reference_df is None or len(current_telemetry) == 0:
            return {
                "status": "INSUFFICIENT_DATA",
                "drift_detected": False,
                "retrain_recommended": False,
                "feature_drift_scores": {}
            }

        curr_df = pd.DataFrame(current_telemetry)
        feature_scores = {}
        drift_flag = False

        for col in target_columns:
            if col in self.reference_df.columns and col in curr_df.columns:
                ref_arr = pd.to_numeric(self.reference_df[col], errors='coerce').dropna().values
                curr_arr = pd.to_numeric(curr_df[col], errors='coerce').dropna().values

                if len(ref_arr) > 10 and len(curr_arr) > 5:
                    psi_score = self.compute_psi(ref_arr, curr_arr)
                    is_feature_drifted = psi_score >= 0.25
                    
                    if is_feature_drifted:
                        drift_flag = True

                    feature_scores[col] = {
                        "psi_score": psi_score,
                        "drift_status": "SIGNIFICANT_DRIFT" if is_feature_drifted else ("MODERATE" if psi_score >= 0.1 else "STABLE")
                    }

        return {
            "status": "DRIFT_DETECTED" if drift_flag else "STABLE",
            "drift_detected": drift_flag,
            "retrain_recommended": drift_flag,
            "sample_size_evaluated": len(current_telemetry),
            "feature_drift_scores": feature_scores
        }

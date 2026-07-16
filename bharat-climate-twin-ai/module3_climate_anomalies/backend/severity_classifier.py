from module3_climate_anomalies.backend.anomaly_config import (
    Z_SEVERE_ABOVE, Z_ABOVE, Z_SLIGHT_ABOVE,
    Z_SLIGHT_BELOW, Z_BELOW, Z_SEVERE_BELOW
)

class ClimateSeverityClassifier:
    """
    Climate Severity Classifier (Module 3 – Phase 3.4).
    Maps Z-scores into standardized semantic warning categories.
    """

    @staticmethod
    def classify(z_score: float) -> str:
        """
        Classify Z-score into a severity tier.
        """
        if z_score >= Z_SEVERE_ABOVE:
            return "Severely Above Normal"
        elif z_score >= Z_ABOVE:
            return "Above Normal"
        elif z_score >= Z_SLIGHT_ABOVE:
            return "Slightly Above Normal"
        elif z_score <= Z_SEVERE_BELOW:
            return "Severely Below Normal"
        elif z_score <= Z_BELOW:
            return "Below Normal"
        elif z_score <= Z_SLIGHT_BELOW:
            return "Slightly Below Normal"
        else:
            return "Normal"

import os

# Output directories
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

GLOBAL_REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
os.makedirs(GLOBAL_REPORTS_DIR, exist_ok=True)

# Tamil Nadu districts expected in coverage
TAMIL_NADU_DISTRICTS = [
    "Chennai", "Coimbatore", "Madurai", "Trichy", "Salem",
    "Vellore", "Thanjavur", "Kanyakumari", "Dindigul", "Erode",
    "Tirunelveli", "Tiruppur", "Thoothukudi", "Namakkal", "Karur"
]

# Required feature keys for AI readiness
REQUIRED_FEATURE_KEYS = [
    "temporal", "spatial", "climate", "quality"
]

# Required repository profile keys
REQUIRED_REPOSITORY_KEYS = [
    "analysis", "features", "indices", "anomalies", "metadata"
]

# Readiness score weights
SCORE_WEIGHTS = {
    "repository_completeness": 0.20,
    "feature_completeness":    0.20,
    "quality_score":           0.20,
    "temporal_coverage":       0.20,
    "spatial_coverage":        0.15,
    "metadata_integrity":      0.05,
}

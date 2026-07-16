import os

DATASET_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "datasets"))
os.makedirs(DATASET_DIR, exist_ok=True)

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

# Schema fields
FEATURE_COUNT = 42
ROLLING_WINDOW_SIZES = [3, 7, 30]

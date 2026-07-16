import os

# Output directory for serialized JSONs
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

GLOBAL_REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
os.makedirs(GLOBAL_REPORTS_DIR, exist_ok=True)

# Scientific index parameters
HEAT_STRESS_THRESHOLD = 35.0  # °C
CONSECUTIVE_DRY_DAYS_THRESHOLD = 1.0  # mm precipitation
WarmDayPercentile = 90.0
CoolDayPercentile = 10.0

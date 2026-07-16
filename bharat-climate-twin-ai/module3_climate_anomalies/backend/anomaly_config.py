import os

# Output directory for serialized JSONs
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

GLOBAL_REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
os.makedirs(GLOBAL_REPORTS_DIR, exist_ok=True)

# Standard deviations limits for z-score severity classifications
Z_SEVERE_ABOVE = 2.0
Z_ABOVE = 1.0
Z_SLIGHT_ABOVE = 0.5
Z_SLIGHT_BELOW = -0.5
Z_BELOW = -1.0
Z_SEVERE_BELOW = -2.0

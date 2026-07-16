import os

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

# Seasons Definition (Months 1-indexed)
SEASONS = {
    "Winter": [12, 1, 2],
    "Summer": [3, 4, 5],
    "Monsoon": [6, 7, 8, 9],
    "Post-Monsoon": [10, 11]
}

# District Coordinates / Center lookups for Tamil Nadu regions
DISTRICTS = {
    "Chennai": {"latitude": 13.0827, "longitude": 80.2707},
    "Coimbatore": {"latitude": 11.0168, "longitude": 76.9558},
    "Madurai": {"latitude": 9.9252, "longitude": 78.1198},
    "Trichy": {"latitude": 10.7905, "longitude": 78.7047},
    "Salem": {"latitude": 11.6643, "longitude": 78.1460},
    "Kanyakumari": {"latitude": 8.0883, "longitude": 77.5385},
    "Vellore": {"latitude": 12.9165, "longitude": 79.1325},
    "Thanjavur": {"latitude": 10.7870, "longitude": 79.1378}
}

# General configuration thresholds
TEMP_HIGH_ALERT = 38.0  # °C
RAIN_EXTREME_ALERT = 50.0  # mm
RISK_THRESHOLD = 2.5

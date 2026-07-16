import os

# Subfolder mappings under local repository path
REPOSITORY_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "repository"))
os.makedirs(REPOSITORY_DIR, exist_ok=True)

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
os.makedirs(REPORTS_DIR, exist_ok=True)

GLOBAL_REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
os.makedirs(GLOBAL_REPORTS_DIR, exist_ok=True)

# Default cache life configuration
CACHE_TTL_SECONDS = 300

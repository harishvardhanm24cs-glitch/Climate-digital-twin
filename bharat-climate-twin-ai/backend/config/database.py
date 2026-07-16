# Delegate database config to backend/database/database.py to maintain single source of truth
from backend.database.database import (
    engine,
    DATABASE_URL,
    SessionLocal,
    Base,
    get_db,
    POSTGRES_USER,
    POSTGRES_PASSWORD,
    POSTGRES_HOST,
    POSTGRES_PORT,
    POSTGRES_DB
)

# Alias POSTGRES_HOST as POSTGRES_SERVER for backwards compatibility with setting configurations
POSTGRES_SERVER = POSTGRES_HOST

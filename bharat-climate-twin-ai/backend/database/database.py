import os
import time
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# Set up database logger
db_logger = logging.getLogger("climate_database")
db_logger.setLevel(logging.INFO)
# Prevent duplicate handlers if module is reloaded
if not db_logger.handlers:
    fh = logging.FileHandler("logs/database.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    fh.setFormatter(formatter)
    db_logger.addHandler(fh)

# Load environment variables from .env
load_dotenv()

# Read credentials from .env, supporting fallback naming conventions
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", os.getenv("POSTGRES_SERVER", "localhost"))
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "bharat_climate_db")

import urllib.parse
encoded_password = urllib.parse.quote_plus(POSTGRES_PASSWORD)
DATABASE_URL = f"postgresql://{POSTGRES_USER}:{encoded_password}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"


# Create SQLAlchemy engine with connection pooling and pre-ping checks
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative Base
Base = declarative_base()

def get_db():
    """
    Context generator for request-scoped database sessions.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_connection_with_retry(retries: int = 5, initial_delay: float = 2.0) -> bool:
    """
    Verify PostgreSQL connection with exponential backoff retries.
    """
    db_logger.info(f"Attempting to verify connection to {POSTGRES_USER}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}...")
    delay = initial_delay
    for attempt in range(1, retries + 1):
        try:
            # Check connection using engine.connect()
            with engine.connect() as conn:
                db_logger.info("Database connection verified successfully.")
                return True
        except Exception as e:
            db_logger.warning(f"Database connection attempt {attempt} failed: {str(e)}")
            if attempt == retries:
                db_logger.error("Maximum database connection retry attempts reached. Connection failed.")
                raise e
            time.sleep(delay)
            delay *= 2.0
    return False

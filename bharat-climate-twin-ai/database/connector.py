import os
import yaml
import logging
import psycopg2
from psycopg2 import pool
from contextlib import contextmanager
from typing import Dict, Any, Generator

# Logger setup
logger = logging.getLogger("climate_data_pipeline")


class PostgreSQLConnector:
    """
    Thread-safe connection pool manager for PostgreSQL/PostGIS.
    Loads settings from config.yaml and supports environment variable overrides.
    """

    _instance = None
    _pool = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(PostgreSQLConnector, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self, config_path: str = "data_pipeline/config.yaml"):
        # Prevent re-initialization if pool already exists
        if PostgreSQLConnector._pool is not None:
            return

        self.config_path = config_path
        self.db_config = self._load_db_config()
        self._initialize_pool()

    def _load_db_config(self) -> Dict[str, Any]:
        """
        Loads database credentials from config yaml file and overrides with environment variables.
        """
        db_defaults = {
            "host": "localhost",
            "port": 5432,
            "dbname": "bharat_climate_db",
            "user": "postgres",
            "password": "password"
        }

        # Load from config yaml
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    full_config = yaml.safe_load(f)
                    if full_config and "database" in full_config:
                        db_defaults.update(full_config["database"])
            except Exception as e:
                logger.warning(f"Failed to load database config from {self.config_path}: {str(e)}. Using defaults.")

        # Environment variable overrides (Twelve-Factor App standard)
        for key in db_defaults.keys():
            env_val = os.environ.get(f"POSTGRES_{key.upper()}")
            if env_val:
                db_defaults[key] = int(env_val) if key == "port" else env_val

        return db_defaults

    def _initialize_pool(self):
        """
        Initializes the psycopg2 ThreadedConnectionPool.
        """
        cfg = self.db_config
        logger.info(f"Initializing connection pool for {cfg['user']}@{cfg['host']}:{cfg['port']}/{cfg['dbname']}")
        
        try:
            PostgreSQLConnector._pool = pool.ThreadedConnectionPool(
                minconn=2,
                maxconn=15,
                host=cfg["host"],
                port=cfg["port"],
                database=cfg["dbname"],
                user=cfg["user"],
                password=cfg["password"]
            )
            logger.info("Database connection pool initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize PostgreSQL connection pool: {str(e)}")
            raise e

    @contextmanager
    def get_connection(self) -> Generator[psycopg2.extensions.connection, None, None]:
        """
        Context manager to acquire a connection from the pool and return it.
        """
        if not PostgreSQLConnector._pool:
            raise RuntimeError("Database connection pool is not initialized.")
            
        conn = None
        try:
            conn = PostgreSQLConnector._pool.getconn()
            yield conn
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}")
            raise e
        finally:
            if conn:
                PostgreSQLConnector._pool.putconn(conn)

    @contextmanager
    def get_cursor(self) -> Generator[psycopg2.extensions.cursor, None, None]:
        """
        Context manager to acquire a connection, open a cursor, commit on success, 
        and rollback transaction on exceptions.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                yield cursor
                conn.commit()
            except Exception as e:
                conn.rollback()
                logger.error(f"Database transaction transaction rolled back: {str(e)}")
                raise e
            finally:
                cursor.close()

    def close_all(self):
        """
        Disposes of all connections in the pool.
        """
        if PostgreSQLConnector._pool:
            logger.info("Closing all database connections in pool")
            PostgreSQLConnector._pool.closeall()
            PostgreSQLConnector._pool = None

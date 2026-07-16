import os
import sys
import psycopg2
import logging

# Setup project path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from database.connector import PostgreSQLConnector
from data_pipeline.monitoring.logger import setup_logger

logger = setup_logger("logs/pipeline.log")


def ensure_database_exists(db_config: dict) -> bool:
    """
    Connects to the default 'postgres' database and verifies if our target
    'bharat_climate_db' database exists. Creates it if missing.
    """
    target_dbname = db_config["dbname"]
    logger.info(f"Checking if database '{target_dbname}' exists...")

    try:
        conn = psycopg2.connect(
            host=db_config["host"],
            port=db_config["port"],
            user=db_config["user"],
            password=db_config["password"],
            database="postgres"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (target_dbname,))
        exists = cursor.fetchone()
        
        if not exists:
            logger.info(f"Database '{target_dbname}' not found. Creating database...")
            cursor.execute(f'CREATE DATABASE "{target_dbname}";')
            logger.info(f"Database '{target_dbname}' created successfully.")
        else:
            logger.info(f"Database '{target_dbname}' already exists.")
            
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Failed to check/create database '{target_dbname}': {str(e)}")
        print(f"Error checking database: {str(e)}")
        return False


def run_database_migrations():
    logger.info("Starting PostgreSQL + PostGIS Ingestion Migrations")
    
    # 1. Load database credentials from config.yaml directly to avoid initializing pool on non-existent database
    import yaml
    db_config = {
        "host": "localhost",
        "port": 5432,
        "dbname": "bharat_climate_db",
        "user": "postgres",
        "password": "password"
    }
    config_path = os.path.join(project_root, "data_pipeline/config.yaml")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                full_config = yaml.safe_load(f)
                if full_config and "database" in full_config:
                    db_config.update(full_config["database"])
        except Exception as e:
            logger.warning(f"Failed to load database config from {config_path}: {str(e)}")
            
    for key in db_config.keys():
        env_val = os.environ.get(f"POSTGRES_{key.upper()}")
        if env_val:
            db_config[key] = int(env_val) if key == "port" else env_val

    # 2. Ensure database exists
    if not ensure_database_exists(db_config):
        logger.error("Database initialization failed. Aborting migrations.")
        sys.exit(1)

    # 3. Re-initialize connector pool
    try:
        connector = PostgreSQLConnector()
    except Exception as e:
        logger.error(f"Failed to initialize pool on target database: {str(e)}")
        sys.exit(1)

    # 4. Enable PostGIS and execute schemas
    has_postgis = False
    try:
        # Step 4a: Check and enable PostGIS extension
        try:
            with connector.get_cursor() as cursor:
                logger.info("Enabling PostGIS extension in database...")
                cursor.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
            has_postgis = True
            logger.info("PostGIS extension enabled successfully.")
        except Exception as pe:
            logger.warning(f"PostGIS extension not available: {str(pe)}. Standard SQL fallback will be used.")
            print("[Warning] PostGIS extension is not installed on this PostgreSQL server. Falling back to standard SQL.")

        # Step 4b: Execute core DDL schema (creates base table)
        with connector.get_cursor() as cursor:
            schema_path = os.path.join(project_root, "database/schemas/create_climate_grid.sql")
            logger.info(f"Reading DDL schemas from {schema_path}")
            
            with open(schema_path, "r", encoding="utf-8") as schema_file:
                schema_ddl = schema_file.read()
                
            logger.info("Executing DDL queries to create base table and temporal indices...")
            cursor.execute(schema_ddl)

            # Step 4c: If PostGIS is active, add geometry column and index
            if has_postgis:
                logger.info("Configuring PostGIS spatial columns and GIST indexing...")
                cursor.execute("""
                    ALTER TABLE public.climate_grid ADD COLUMN IF NOT EXISTS geom geometry(Point, 4326);
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_climate_grid_geom ON public.climate_grid USING GIST (geom);
                """)
                # Sync any existing records just in case
                cursor.execute("""
                    UPDATE public.climate_grid SET geom = ST_GeomFromEWKT(geom_wkt) WHERE geom IS NULL AND geom_wkt IS NOT NULL;
                """)
                logger.info("PostGIS spatial schema setup complete.")

        logger.info("PostgreSQL database migrations completed successfully.")
        print("Database migrations applied successfully!")
        
    except Exception as e:
        logger.error(f"Migrations run failed with error: {str(e)}")
        print(f"Migrations failed: {str(e)}")
        sys.exit(1)
    finally:
        connector.close_all()


if __name__ == "__main__":
    run_database_migrations()

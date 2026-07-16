import os
import io
import time
import logging
import pandas as pd
import numpy as np
import psycopg2
from sqlalchemy import text
from backend.database.database import (
    engine, Base, POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB
)
from backend.database.models import ClimateGrid, DatasetMetadata, PipelineExecution
from data_pipeline.feature_engineering.engine import ClimateFeatureEngine

# Setup DB logger
db_logger = logging.getLogger("climate_database")

def ensure_database_exists():
    """
    Connect to default 'postgres' database and verify if 'bharat_climate_db' exists.
    Create it if missing.
    """
    db_logger.info(f"Checking if target database '{POSTGRES_DB}' exists...")
    conn = None
    try:
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            database="postgres"
        )
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (POSTGRES_DB,))
            exists = cur.fetchone()
            if not exists:
                db_logger.info(f"Database '{POSTGRES_DB}' not found. Creating database...")
                cur.execute(f'CREATE DATABASE "{POSTGRES_DB}";')
                db_logger.info(f"Database '{POSTGRES_DB}' created successfully.")
            else:
                db_logger.info(f"Database '{POSTGRES_DB}' already exists.")
    except Exception as e:
        db_logger.error(f"Error checking/creating database '{POSTGRES_DB}': {str(e)}")
        raise e
    finally:
        if conn:
            conn.close()

def init_database_schema():
    """
    Verify schema, extensions, and tables. Create if missing.
    """
    ensure_database_exists()
    
    db_logger.info("Initializing database schema, extensions, and tables...")
    conn = None
    try:
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            database=POSTGRES_DB
        )
        conn.autocommit = True
        with conn.cursor() as cur:
            # Create schema climate
            db_logger.info("Creating 'climate' schema if missing...")
            cur.execute("CREATE SCHEMA IF NOT EXISTS climate;")
            
            # Enable PostGIS extension
            db_logger.info("Enabling PostGIS extension in database...")
            cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")

            # Drop old tables to apply new schema definition cleanly
            db_logger.info("Dropping old tables if they exist to apply new schema columns...")
            cur.execute("DROP TABLE IF EXISTS climate.climate_grid CASCADE;")
            cur.execute("DROP TABLE IF EXISTS climate.dataset_metadata CASCADE;")
            cur.execute("DROP TABLE IF EXISTS climate.pipeline_execution CASCADE;")
            cur.execute("DROP TABLE IF EXISTS climate.spatial_regions CASCADE;")
            
        db_logger.info("Creating database tables using SQLAlchemy ORM...")
        # Create all tables using SQLAlchemy ORM
        Base.metadata.create_all(engine)

        db_logger.info("Database schema initialized successfully.")
    except Exception as e:
        db_logger.error(f"Failed to initialize database schema: {str(e)}")
        raise e
    finally:
        if conn:
            conn.close()

def generate_grid_id(df: pd.DataFrame) -> pd.Series:
    """
    Auto-generate unique grid cell identifiers based on lat/lon centroids.
    """
    lat_round = (df["latitude"] / 0.25).round() * 0.25
    lon_round = (df["longitude"] / 0.25).round() * 0.25
    lat_id = (lat_round * 100).round().astype(int)
    lon_id = (lon_round * 100).round().astype(int)
    return "IN_GRID_" + lat_id.astype(str) + "_" + lon_id.astype(str)

def bulk_copy_df_to_db(df: pd.DataFrame, table_name: str = "climate.climate_grid"):
    """
    High-performance copy of a pandas DataFrame to PostgreSQL table using COPY command.
    """
    conn = None
    try:
        conn = psycopg2.connect(
            host=POSTGRES_HOST,
            port=POSTGRES_PORT,
            user=POSTGRES_USER,
            password=POSTGRES_PASSWORD,
            database=POSTGRES_DB
        )
        conn.autocommit = True
        with conn.cursor() as cur:
            # Prepare buffer
            output = io.StringIO()
            # Write data to buffer in CSV format without index, with header=False
            df.to_csv(output, index=False, header=False, sep='\t', na_rep='\\N')
            output.seek(0)
            
            columns = df.columns.tolist()
            col_string = ", ".join(columns)
            
            db_logger.info(f"Executing COPY for {len(df)} records into {table_name}...")
            cur.copy_expert(f"COPY {table_name} ({col_string}) FROM STDIN WITH NULL '\\N' DELIMITER '\t'", output)
            db_logger.info(f"COPY execution finished successfully.")
    except Exception as e:
        db_logger.error(f"Bulk COPY execution failed: {str(e)}")
        raise e
    finally:
        if conn:
            conn.close()

def import_csv_in_chunks(file_path: str, chunk_size: int = 200000, max_rows: int = None) -> int:
    """
    Reads a large CSV file in chunks, processes/enriches columns, and performs a bulk COPY.
    """
    start_time = time.perf_counter()
    db_logger.info(f"Starting chunked ingestion of file: {file_path}")
    
    if not os.path.exists(file_path):
        db_logger.error(f"CSV file not found: {file_path}")
        return 0

    total_records = 0
    feature_engine = ClimateFeatureEngine()
    
    # Read chunk-by-chunk to save memory
    row_count_read = 0
    
    # Check total rows in file for logging
    try:
        for chunk in pd.read_csv(file_path, chunksize=chunk_size):
            chunk_len = len(chunk)
            row_count_read += chunk_len
            
            # Map columns
            if "date" in chunk.columns:
                chunk = chunk.rename(columns={"date": "observation_date"})
            
            # Standardize date column type
            chunk["observation_date"] = pd.to_datetime(chunk["observation_date"]).dt.date
            
            # Generate grid_id if missing
            if "grid_id" not in chunk.columns:
                chunk["grid_id"] = generate_grid_id(chunk)
            
            # Recalculate temperature range if missing
            if "temperature_range" not in chunk.columns:
                if "max_temperature" in chunk.columns and "min_temperature" in chunk.columns:
                    chunk["temperature_range"] = (chunk["max_temperature"] - chunk["min_temperature"]).round(2)
                else:
                    chunk["temperature_range"] = 0.0
                    
            # Compute rolling averages and indicators
            # Make sure all columns expected by feature engine are present
            if "rainfall" not in chunk.columns: chunk["rainfall"] = 0.0
            if "max_temperature" not in chunk.columns: chunk["max_temperature"] = 0.0
            if "min_temperature" not in chunk.columns: chunk["min_temperature"] = 0.0
            
            # Run engine
            try:
                # Rename columns temporarily for the feature engine if needed
                feat_input = chunk.rename(columns={"observation_date": "date"})
                feat_df = feature_engine.run_pipeline(feat_input)
                
                # Map engineered columns back
                chunk["rainfall_7day_avg"] = feat_df["rainfall_roll_avg_7d"].round(2)
                chunk["rainfall_30day_avg"] = feat_df["rainfall_roll_avg_30d"].round(2)
                chunk["temperature_7day_avg"] = feat_df["temp_roll_avg_7d"].round(2)
                chunk["temperature_30day_avg"] = feat_df["temp_roll_avg_30d"].round(2)
                chunk["heatwave_indicator"] = feat_df["heatwave_indicator"].astype(bool)
                chunk["drought_indicator"] = feat_df["drought_indicator"].astype(bool)
                chunk["risk_score"] = feat_df["climate_anomaly_score"].round(2)
            except Exception as fe:
                db_logger.warning(f"Feature calculation failed for chunk: {str(fe)}. Using defaults.")
                chunk["rainfall_7day_avg"] = chunk["rainfall"]
                chunk["rainfall_30day_avg"] = chunk["rainfall"]
                chunk["temperature_7day_avg"] = chunk["max_temperature"]
                chunk["temperature_30day_avg"] = chunk["max_temperature"]
                chunk["heatwave_indicator"] = False
                chunk["drought_indicator"] = False
                chunk["risk_score"] = 0.0
                
            # Build PostGIS EWKT geometries: SRID=4326;POINT(lon lat)
            chunk["geom"] = chunk.apply(lambda r: f"SRID=4326;POINT({r['longitude']:.4f} {r['latitude']:.4f})", axis=1)
            
            # Align with target schema columns
            db_cols = [
                "grid_id", "observation_date", "latitude", "longitude", "rainfall",
                "max_temperature", "min_temperature", "temperature_range",
                "rainfall_7day_avg", "rainfall_30day_avg", "temperature_7day_avg", "temperature_30day_avg",
                "heatwave_indicator", "drought_indicator", "risk_score", "geom"
            ]
            
            # Keep only required columns
            upload_df = chunk[db_cols].copy()
            
            # Execute Copy
            bulk_copy_df_to_db(upload_df, "climate.climate_grid")
            total_records += chunk_len
            db_logger.info(f"Ingested chunk of size {chunk_len}. Total rows processed: {total_records}")
            
            if max_rows and total_records >= max_rows:
                db_logger.info(f"Reached max rows limit of {max_rows}. Stopping.")
                break
                
    except Exception as e:
        db_logger.error(f"Failed to ingest CSV file {file_path}: {str(e)}")
        raise e
        
    elapsed = time.perf_counter() - start_time
    db_logger.info(f"Ingestion of {file_path} completed successfully in {elapsed:.4f}s. Processed {total_records} rows.")
    return total_records

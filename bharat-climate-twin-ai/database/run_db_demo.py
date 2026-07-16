import os
import sys
import pandas as pd
import logging

# Setup project path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from database.migrations.run_migrations import run_database_migrations
from database.connector import PostgreSQLConnector
from database.services.insertion_service import ClimateGridInsertionService
from database.services.query_service import ClimateGridQueryService
from data_pipeline.monitoring.logger import setup_logger


def run_database_integration_demo():
    # Setup logger
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing PostGIS Integration Verification Demo")

    # 1. Execute database migrations (Creates DB, enables PostGIS, sets up tables and indexes)
    print("Applying database migrations...")
    try:
        run_database_migrations()
    except Exception as e:
        print(f"\n[Warning] Migration run failed: {str(e)}")
        print("Please verify PostgreSQL service is running and credentials in data_pipeline/config.yaml are correct.")
        print("You can override password by setting environment variable: $env:POSTGRES_PASSWORD='your_password'")
        sys.exit(1)

    # 2. Check and load the Tamil Nadu gridded climate dataset
    grid_csv_path = os.path.join(project_root, "data/processed/tamil_nadu_climate_grid.csv")
    if not os.path.exists(grid_csv_path):
        print(f"Error: Gridded dataset not found at {grid_csv_path}. Please run Geospatial Grid Engine first.")
        sys.exit(1)

    print(f"Loading gridded climate records from: {grid_csv_path}")
    df_grid = pd.read_csv(grid_csv_path)
    print(f"Loaded {len(df_grid)} gridded rows successfully.")

    # 3. Instantiate connector and services
    connector = PostgreSQLConnector()
    insertion_service = ClimateGridInsertionService(connector)
    query_service = ClimateGridQueryService(connector)

    try:
        # 4. Perform bulk ingestion/upsert
        print("\n--- Step 1: Bulk Ingestion (UPSERT) ---")
        inserted_rows = insertion_service.insert_grid_records(df_grid)
        print(f"Successfully processed and ingested {inserted_rows} records into PostGIS.")

        # 5. Run temporal-spatial queries
        print("\n--- Step 2: Temporal Grid Cell Query ---")
        # Querying Chennai grid cell centroid: Lat 13.08 -> Grid Centroid 13.00, Lon 80.27 -> Grid Centroid 80.25
        chennai_grid_id = "IN_TN_G_1300_8025"
        df_chennai = query_service.get_by_grid_id(chennai_grid_id, "2026-06-01", "2026-06-10")
        print(f"Chronological query for grid cell '{chennai_grid_id}' returned {len(df_chennai)} rows:")
        print(df_chennai[["date", "latitude", "longitude", "rainfall", "max_temperature", "risk_score"]].head(5))

        print("\n--- Step 3: Spatial Snapshot Query by Date ---")
        df_snapshot = query_service.get_by_date("2026-06-05")
        print(f"Snapshot query for date '2026-06-05' returned {len(df_snapshot)} gridded cells across Tamil Nadu:")
        print(df_snapshot[["grid_id", "latitude", "longitude", "rainfall", "risk_score"]].head(5))

        print("\n--- Step 4: PostGIS Point-Proximity Radius Query ---")
        # Query within 75km of Chennai (lat 13.08, lon 80.27) on June 5th
        lat_c, lon_c = 13.08, 80.27
        radius_km = 75.0
        df_radius = query_service.get_within_radius(lat_c, lon_c, radius_km, date="2026-06-05")
        print(f"PostGIS Point-Proximity query (within {radius_km} km of Chennai) on June 5th returned {len(df_radius)} cells:")
        print(df_radius[["grid_id", "latitude", "longitude", "rainfall", "risk_score"]])

        print("\n--- Step 5: PostGIS Bounding Box Query ---")
        # Query bounding box covering Chennai & Vellore (lat: [12.5, 13.5], lon: [79.0, 80.5])
        df_bbox = query_service.get_within_bbox(12.5, 13.5, 79.0, 80.5, date="2026-06-05")
        print(f"PostGIS Bounding Box query on June 5th returned {len(df_bbox)} cells:")
        print(df_bbox[["grid_id", "latitude", "longitude", "rainfall", "risk_score"]])

        print("\n=========================================================")
        print("PostgreSQL + PostGIS Integration Demo Completed Successfully!")
        print("=========================================================")

    except Exception as e:
        print(f"\nDemo script encountered a database error: {str(e)}")
        logger.error(f"Demo script database query error: {str(e)}", exc_info=True)
    finally:
        connector.close_all()


if __name__ == "__main__":
    run_database_integration_demo()

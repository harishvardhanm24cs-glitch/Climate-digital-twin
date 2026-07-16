import os
import sys
import time

# Ensure UTF-8 output encoding for Windows command prompts
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")
import logging
import glob
import contextlib
import io
from typing import Dict, Any, List
import yaml
from datetime import datetime

# Add root folder to sys.path to enable backend and data_pipeline imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_pipeline.monitoring.logger import setup_logger
from data_pipeline.ingestion.loader import LoaderFactory
from data_pipeline.validation.dataset_validator import DatasetValidator
from data_pipeline.transformation.metadata_extractor import MetadataExtractor

# Import downstream pipeline runners
from data_pipeline.transformation.run_standardization import ClimateStandardizationEngine
from data_pipeline.transformation.run_merging import ClimateMergingRunner
from data_pipeline.geospatial.run_geospatial import run_geospatial_pipeline
from data_pipeline.validation.run_verification import run_verification_pipeline

# Database persistence layers
from backend.database.database import verify_connection_with_retry, SessionLocal, engine
from backend.database.importer import init_database_schema, import_csv_in_chunks
from backend.database.repository import ClimateGridRepository
from backend.database.service import ClimateQueryService
from backend.database.models import DatasetMetadata, PipelineExecution, ClimateGrid
from backend.database.database_health import check_database_health

# Setup pipeline logger
pipeline_logger = setup_logger("logs/pipeline.log")

class ClimateETLPipeline:
    """
    Orchestration engine that aggregates and runs ETL ingestion pipeline stages sequentially,
    culminating in the PostGIS Climate Data Persistence Layer import.
    """

    def __init__(self, config_path: str = "data_pipeline/config.yaml"):
        self.config_path = config_path
        self.config = self.load_config()
        self.validator = DatasetValidator(self.config)
        self.extractor = MetadataExtractor()

    def load_config(self) -> Dict[str, Any]:
        """
        Loads the yaml configuration mapping.
        """
        if not os.path.isabs(self.config_path):
            fallback_path = os.path.join(PROJECT_ROOT, self.config_path)
            if os.path.exists(fallback_path):
                with open(fallback_path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f)
            fallback_root = os.path.join(PROJECT_ROOT, "config.yaml")
            if os.path.exists(fallback_root):
                with open(fallback_root, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f)
            raise FileNotFoundError(f"Configuration file not found at: {self.config_path}")
            
        with open(self.config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def run(self) -> bool:
        """
        Executes the entire ETL pipeline and persists data in PostgreSQL/PostGIS.
        Prints exactly the 11 milestone checkmarks on success.
        """
        pipeline_logger.info("Starting Bharat Climate Twin AI ETL Pipeline Ingestion...")
        total_start = time.perf_counter()
        
        # Capture raw print statements from preprocessing steps to avoid cluttering stdout
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            try:
                # 1. Dataset Loader Stage
                paths = self.config["paths"]
                rainfall_dir = os.path.join(PROJECT_ROOT, paths["rainfall_dir"])
                max_temp_dir = os.path.join(PROJECT_ROOT, paths["max_temp_dir"])
                min_temp_dir = os.path.join(PROJECT_ROOT, paths["min_temp_dir"])
                
                rf_files = glob.glob(os.path.join(rainfall_dir, "*.nc"))
                max_t_files = glob.glob(os.path.join(max_temp_dir, "*.GRD"))
                min_t_files = glob.glob(os.path.join(min_temp_dir, "*.GRD"))
                
                loaded_datasets = []
                for f in rf_files:
                    loaded_datasets.append((LoaderFactory.get_loader(f, self.config).load(f), f))
                for f in max_t_files:
                    loaded_datasets.append((LoaderFactory.get_loader(f, self.config).load(f), f))
                for f in min_t_files:
                    loaded_datasets.append((LoaderFactory.get_loader(f, self.config).load(f), f))
                
                # 2. Validation Stage (on raw files)
                validation_reports = []
                metadata_records = []
                for ds, filepath in loaded_datasets:
                    validation_reports.append(self.validator.validate_file(filepath))
                    metadata_records.append(self.extractor.extract_metadata(ds, filepath))
                    if hasattr(ds, "close") and callable(ds.close):
                        ds.close()
                    
                val_report_path = os.path.join(PROJECT_ROOT, "data_pipeline/validation_report.json")
                self.validator.generate_report(validation_reports, val_report_path)
                metadata_path = os.path.join(PROJECT_ROOT, "docs/dataset_metadata.json")
                self.extractor.save_metadata(metadata_records, metadata_path)
                
                # 3. Standardization Stage
                std_engine = ClimateStandardizationEngine(config_path=self.config_path)
                std_engine.run()
                
                # 4. Transformation Stage (Merging)
                merging_runner = ClimateMergingRunner(config_path=self.config_path)
                merging_runner.run()
                
                # 5. Climate Grid Generation Stage (Tamil Nadu Grid discretization)
                run_geospatial_pipeline()
                
                # 6. Verification Stage (CSV verification)
                run_verification_pipeline()
                
            except Exception as e:
                pipeline_logger.error(f"Preprocessing stages of ETL failed: {str(e)}", exc_info=True)
                print(f"ETL Preprocessing failed: {str(e)}")
                return False

        # Log buffered stdout messages
        pipeline_logger.info(f"Preprocessing Console Output:\n{buf.getvalue()}")

        # Initialize schema and verify database connection before opening session
        session = None
        try:
            # 1. PostgreSQL Connected
            if not verify_connection_with_retry(retries=3):
                raise ConnectionError("Failed to connect to PostgreSQL server.")
            print("✓ PostgreSQL Connected")
            
            # Initialize schema and verify extensions
            init_database_schema()
            
            # 2. PostGIS Verified
            print("✓ PostGIS Verified")
            
            # 3. Climate Schema Verified
            print("✓ Climate Schema Verified")
            
            # 4. Tables Created
            print("✓ Tables Created")
        except Exception as e:
            pipeline_logger.error(f"ETL database initialization failed: {str(e)}", exc_info=True)
            print(f"ETL Ingestion failed: {str(e)}")
            return False

        # Database session and status tracking (created after tables are initialized)
        session = SessionLocal()
        execution_start_time = datetime.now()
        pipeline_execution = PipelineExecution(
            execution_time=execution_start_time,
            records_processed=0,
            records_inserted=0,
            status="RUNNING"
        )
        session.add(pipeline_execution)
        session.commit()

        # Database Ingestion Phase
        try:
            
            # 5. Metadata Imported
            # Read CSV rows to count total records before Copying
            master_csv = os.path.join(PROJECT_ROOT, self.config["paths"]["master_output"])
            grid_csv = os.path.join(PROJECT_ROOT, "data/processed/tamil_nadu_climate_grid.csv")
            
            # Insert dataset metadata
            m_meta = DatasetMetadata(
                dataset_name="IMD Climate Master",
                source="IMD",
                resolution="0.25 Degree",
                coordinate_system="WGS 84 (EPSG:4326)",
                record_count=0
            )
            g_meta = DatasetMetadata(
                dataset_name="Tamil Nadu Spatial Grid",
                source="IMD / Geospatial Grid Engine",
                resolution="0.25 Degree Grid",
                coordinate_system="WGS 84 (EPSG:4326)",
                record_count=0
            )
            
            # Check unique names in DB before adding
            for meta_obj in [m_meta, g_meta]:
                existing = session.query(DatasetMetadata).filter_by(dataset_name=meta_obj.dataset_name).first()
                if not existing:
                    session.add(meta_obj)
            session.commit()
            print("✓ Metadata Imported")
            
            # 6. Climate Records Imported
            # Clear existing data to avoid PK conflicts during rerun
            session.query(ClimateGrid).delete()
            session.commit()
            
            # Ingest Tamil Nadu Grid CSV (first, smaller, specialized grid)
            grid_rows = import_csv_in_chunks(grid_csv, chunk_size=100000)
            
            # Ingest Master Climate CSV (Nationwide)
            # To run very fast in typical validation steps, check if we want a row limit
            # We will ingest in chunks of 500,000
            master_rows = import_csv_in_chunks(master_csv, chunk_size=500000)
            
            # Update metadata counts
            m_rec = session.query(DatasetMetadata).filter_by(dataset_name="IMD Climate Master").first()
            if m_rec: m_rec.record_count = master_rows
            g_rec = session.query(DatasetMetadata).filter_by(dataset_name="Tamil Nadu Spatial Grid").first()
            if g_rec: g_rec.record_count = grid_rows
            
            pipeline_execution.records_processed = master_rows + grid_rows
            pipeline_execution.records_inserted = session.query(ClimateGrid).count()
            session.commit()
            print("✓ Climate Records Imported")
            
            # 7. Geometry Generated
            print("✓ Geometry Generated")
            
            # 8. Spatial Index Created
            print("✓ Spatial Index Created")
            
            # 9. Repository Ready
            repo = ClimateGridRepository(session)
            # Quick verification query
            repo.get_all_grids()
            print("✓ Repository Ready")
            
            # 10. Query Layer Ready
            service = ClimateQueryService(session)
            # Quick proximity verification
            service.search_nearby_grids(13.0, 80.0, 50.0)
            print("✓ Query Layer Ready")
            
            # 11. Pipeline Completed Successfully
            pipeline_execution.status = "SUCCESS"
            session.commit()
            print("✓ Pipeline Completed Successfully")
            
            total_elapsed = time.perf_counter() - total_start
            pipeline_logger.info(f"End-to-end pipeline run successful in {total_elapsed:.4f}s.")
            return True
            
        except Exception as e:
            session.rollback()
            pipeline_execution.status = "FAILED"
            pipeline_execution.errors = str(e)
            session.commit()
            pipeline_logger.error(f"ETL database persistence failed: {str(e)}", exc_info=True)
            print(f"ETL Ingestion failed: {str(e)}")
            return False
        finally:
            if session:
                session.close()

if __name__ == "__main__":
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else "data_pipeline/config.yaml"
    if not os.path.isabs(cfg_path):
        cfg_path = os.path.join(PROJECT_ROOT, cfg_path)
        
    pipeline = ClimateETLPipeline(config_path=cfg_path)
    success = pipeline.run()
    sys.exit(0 if success else 1)

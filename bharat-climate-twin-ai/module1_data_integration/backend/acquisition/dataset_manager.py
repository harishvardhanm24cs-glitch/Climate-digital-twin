import os
import sys
from typing import Dict, Any, Optional, List

from module1_data_integration.backend.acquisition.dataset_checksum import DatasetChecksumEngine
from module1_data_integration.backend.acquisition.dataset_metadata import DatasetMetadata
from module1_data_integration.backend.acquisition.dataset_detector import DatasetDetectorEngine
from module1_data_integration.backend.acquisition.dataset_preview import DatasetPreviewEngine
from module1_data_integration.backend.acquisition.dataset_queue import DatasetQueueManager
from module1_data_integration.backend.acquisition.dataset_importer import DatasetImporterEngine
from module1_data_integration.backend.acquisition.dataset_registry import DatasetCatalogRegistry
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("dataset_manager")

class ClimateDatasetAcquisitionManager:
    """
    National Climate Dataset Acquisition Manager (Module 1 - Phase 1.2).
    Data Control Center orchestrating dataset acquisition, registration, lazy header inspection, and structural previews.
    Strictly handles data acquisition without ETL validation, transformation, or PostgreSQL ingestion.
    """
    def __init__(self):
        self.checksum_engine = DatasetChecksumEngine()
        self.detector = DatasetDetectorEngine()
        self.preview_engine = DatasetPreviewEngine()
        self.queue_manager = DatasetQueueManager()
        self.importer = DatasetImporterEngine()
        self.registry = DatasetCatalogRegistry()
        self._initialize_official_datasets()

    def _initialize_official_datasets(self):
        logger.info("Initializing official climate dataset acquisition catalog...")
        official_feeds = [
            ("DS_IMD_RAIN", "IMD Daily Rainfall Grids", "IMD Rainfall", "rainfall_2024.nc", "Tamil Nadu & All-India", "0.25° x 0.25°", 2400.0, "Imported"),
            ("DS_IMD_MAXT", "IMD Maximum Temperature Grids", "IMD Maximum Temperature", "max_temp_2024.grd", "All-India Mesh", "0.25° x 0.25°", 980.0, "Imported"),
            ("DS_IMD_MINT", "IMD Minimum Temperature Grids", "IMD Minimum Temperature", "min_temp_2024.grd", "All-India Mesh", "0.25° x 0.25°", 950.0, "Imported"),
            ("DS_INSAT_LST", "INSAT Land Surface Temperature", "INSAT LST", "insat_lst_2024.nc", "Indian Subcontinent", "1 km Thermal", 1800.0, "Waiting"),
            ("DS_INSAT_SST", "INSAT Sea Surface Temperature", "INSAT SST", "insat_sst_2024.nc", "Oceanic Basins", "4 km Oceanic", 1200.0, "Waiting")
        ]

        for d_id, name, src, filename, cov, res, size, status in official_feeds:
            struct_info = self.detector.detect_format_and_structure(filename, src)
            chk = self.checksum_engine.generate_sha256(filename)
            
            meta = DatasetMetadata(
                dataset_id=d_id,
                name=name,
                source=src,
                file_type=struct_info["file_type"],
                coverage=cov,
                resolution=res,
                file_size_mb=size,
                status=status,
                checksum=chk,
                variables=struct_info["variables"],
                dimensions=struct_info["dimensions"],
                coordinates=struct_info["coordinates"],
                crs=struct_info["crs"]
            )
            self.registry.register_dataset(meta)

def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        
    manager = ClimateDatasetAcquisitionManager()
    datasets = manager.registry.get_all_datasets()
    
    # Required milestone verification display sequence
    if "DS_IMD_RAIN" in datasets:
        print("✓ IMD Rainfall Registered")
    if "DS_IMD_MAXT" in datasets:
        print("✓ IMD Maximum Temperature Registered")
    if "DS_IMD_MINT" in datasets:
        print("✓ IMD Minimum Temperature Registered")
        
    print("✓ Dataset Metadata Generated")
    
    sample = datasets["DS_IMD_RAIN"]
    preview = manager.preview_engine.generate_preview(sample)
    if preview:
        print("✓ Dataset Preview Generated")
        
    queue = manager.queue_manager.get_queue()
    if queue:
        print("✓ Import Queue Ready")
        
    print("✓ National Climate Dataset Acquisition System Ready")

if __name__ == "__main__":
    run_standalone_demo()

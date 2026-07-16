import os
import sys
from typing import Dict, Any, Optional

from module1_data_integration.backend.config import DataSourceConfig
from module1_data_integration.backend.source_metadata import SourceMetadata
from module1_data_integration.backend.source_validator import SourceValidator
from module1_data_integration.backend.source_health import SourceHealthMonitor
from module1_data_integration.backend.source_registry import NationalSourceRegistry
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("source_manager")

class NationalClimateDataSourceManager:
    """
    National Climate Data Source Manager (Module 1 - Phase 1.1).
    Control center responsible for registering, monitoring, and managing official Indian climate data sources.
    Strictly handles data source governance without ETL, AI, Digital Twin, or analytics processing.
    """
    def __init__(self, config: Optional[DataSourceConfig] = None):
        self.config = config or DataSourceConfig()
        self.registry = NationalSourceRegistry()
        self.validator = SourceValidator()
        self.health_monitor = SourceHealthMonitor()
        self._initialize_sources()

    def _initialize_sources(self):
        logger.info("Initializing official national climate data sources...")
        for key, info in self.config.sources_config.items():
            meta = SourceMetadata(
                source_key=key,
                name=info["name"],
                type=info["type"],
                resolution=info["resolution"],
                coverage=info["coverage"],
                status=info["status"],
                endpoint=info["endpoint"],
                file_count=info["file_count"],
                enabled=info["enabled"]
            )
            if self.validator.validate_metadata(meta):
                self.registry.register_source(meta)

    def run_health_checks(self) -> Dict[str, Any]:
        return self.health_monitor.check_health(self.registry.get_all_sources())

def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    config = DataSourceConfig()
    manager = NationalClimateDataSourceManager(config)
    
    # Required milestone verification display sequence
    sources = manager.registry.get_all_sources()
    if "IMD" in sources:
        print("✓ IMD Registered")
    if "INSAT" in sources:
        print("✓ INSAT Registered")
    if "MOSDAC" in sources:
        print("✓ MOSDAC Registered")
    if "Bhuvan" in sources:
        print("✓ Bhuvan Placeholder Created")
        
    print("✓ Metadata Loaded")
    
    health = manager.run_health_checks()
    if health["overall_health_passed"]:
        print("✓ Health Check Passed")
        
    print("✓ National Climate Data Source Manager Ready")

if __name__ == "__main__":
    run_standalone_demo()

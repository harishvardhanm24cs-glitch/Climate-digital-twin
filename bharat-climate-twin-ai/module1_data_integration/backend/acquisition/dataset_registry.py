from typing import Dict, Any, Optional, List
from module1_data_integration.backend.acquisition.dataset_metadata import DatasetMetadata
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("dataset_registry")

class DatasetCatalogRegistry:
    """
    Acquisition Dataset Catalog Registry.
    Tracks all acquired and registered climate datasets.
    """
    def __init__(self):
        self._catalog: Dict[str, DatasetMetadata] = {}

    def register_dataset(self, metadata: DatasetMetadata) -> None:
        self._catalog[metadata.dataset_id] = metadata
        logger.info(f"Registered acquired climate dataset: [{metadata.dataset_id}] ({metadata.name})")

    def get_dataset(self, dataset_id: str) -> Optional[DatasetMetadata]:
        return self._catalog.get(dataset_id)

    def get_all_datasets(self) -> Dict[str, DatasetMetadata]:
        return self._catalog

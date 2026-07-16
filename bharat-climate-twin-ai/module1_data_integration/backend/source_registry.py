from typing import Dict, Any, Optional, List
from module1_data_integration.backend.source_metadata import SourceMetadata
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("source_registry")

class NationalSourceRegistry:
    """
    National Data Source Registry.
    Tracks, registers, and exposes metadata for official Indian climate observation feeds.
    """
    def __init__(self):
        self._registry: Dict[str, SourceMetadata] = {}

    def register_source(self, meta: SourceMetadata) -> None:
        self._registry[meta.source_key] = meta
        logger.info(f"Registered official climate data source: [{meta.source_key}] ({meta.name})")

    def get_source(self, source_key: str) -> Optional[SourceMetadata]:
        return self._registry.get(source_key)

    def get_all_sources(self) -> Dict[str, SourceMetadata]:
        return self._registry

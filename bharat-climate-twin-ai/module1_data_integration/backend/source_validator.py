from typing import Dict, Any
from module1_data_integration.backend.source_metadata import SourceMetadata
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("source_validator")

class SourceValidator:
    """
    Data Source Configuration & Metadata Validator.
    Verifies completeness of endpoint parameters and metadata configuration schemas.
    """
    def validate_metadata(self, meta: SourceMetadata) -> bool:
        if not meta.source_key or not meta.name or not meta.endpoint:
            logger.error(f"Validation failed for source {meta.source_key}: Missing required metadata parameters.")
            return False
        logger.info(f"Metadata validated successfully for source [{meta.source_key}].")
        return True

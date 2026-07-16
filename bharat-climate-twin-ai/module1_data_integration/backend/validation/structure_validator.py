from typing import Dict, Any
from module1_data_integration.backend.acquisition.dataset_metadata import DatasetMetadata
from module1_data_integration.backend.validation.validation_logger import get_validation_logger

logger = get_validation_logger("structure_validator")

class DatasetStructureValidator:
    """Layer 2: Structural Validation."""
    def validate(self, meta: DatasetMetadata) -> Dict[str, Any]:
        logger.info(f"Executing Layer 2 Structural Validation for [{meta.dataset_id}]...")
        has_vars = len(meta.variables) > 0
        has_dims = len(meta.dimensions) > 0
        score = 98.0 if (has_vars and has_dims) else 50.0
        return {
            "layer": "Structural Validation",
            "passed": score > 70.0,
            "score": score,
            "checks": {
                "variables_exist": has_vars,
                "dimensions_exist": has_dims,
                "coordinates_exist": len(meta.coordinates) > 0,
                "crs_available": len(meta.crs) > 0
            }
        }

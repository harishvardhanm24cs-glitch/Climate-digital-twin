import os
import json
from typing import Dict, Any
from module1_data_integration.backend.validation.validation_logger import get_validation_logger

logger = get_validation_logger("validation_registry")

class ValidationRuleRegistry:
    """
    Validation Rule Registry.
    Loads dynamic physical boundaries, coordinate limits, and temporal rules from validation_rules.json.
    """
    def __init__(self, rule_file: str = "module1_data_integration/backend/validation/validation_rules.json"):
        self.rule_file = rule_file
        self.rules = self._load_rules()

    def _load_rules(self) -> Dict[str, Any]:
        if os.path.exists(self.rule_file):
            try:
                with open(self.rule_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    logger.info(f"Loaded validation rule registry from [{self.rule_file}].")
                    return data
            except Exception as e:
                logger.error(f"Failed to load rule registry file: {str(e)}")
        
        # Fallback default rules
        return {
            "climate_rules": {"rainfall": {"min_mm": 0.0, "max_mm": 1000.0}, "temperature": {"min_celsius": -20.0, "max_celsius": 60.0}},
            "spatial_rules": {"latitude": {"min": 6.0, "max": 38.5}, "longitude": {"min": 68.0, "max": 97.5}}
        }

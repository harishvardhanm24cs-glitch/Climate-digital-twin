from typing import Dict, Any, List, Optional, Callable
from ai_engine.intelligence.intelligence_config import ClimateIntelligenceConfig
from ai_engine.intelligence.intelligence_repository import ClimateIntelligenceRepository
from ai_engine.intelligence.intelligence_engine import ClimateIntelligenceEngine
from ai_engine.intelligence.event_dispatcher import EventDispatcher
from ai_engine.intelligence.intelligence_logger import get_intelligence_logger

logger = get_intelligence_logger("intelligence_manager")

class ClimateIntelligenceManager:
    """
    Intelligence Manager Layer (Module 2).
    Coordinates all intelligence modules, manages lifecycle, registers downstream AI subscribers,
    and supports clean dependency injection.
    """
    def __init__(
        self,
        config: Optional[ClimateIntelligenceConfig] = None,
        repository: Optional[ClimateIntelligenceRepository] = None,
        dispatcher: Optional[EventDispatcher] = None
    ):
        self.config = config or ClimateIntelligenceConfig()
        self.dispatcher = dispatcher or EventDispatcher()
        self.engine = ClimateIntelligenceEngine(
            config=self.config,
            repository=repository,
            dispatcher=self.dispatcher
        )
        self._registered_ai_modules: Dict[str, Any] = {}
        logger.info(f"Initialized ClimateIntelligenceManager v{self.config.version}")

    def register_ai_module(self, module_name: str, module_instance: Any) -> None:
        """Registers downstream AI forecasting/simulation modules into the intelligence lifecycle."""
        self._registered_ai_modules[module_name] = module_instance
        logger.info(f"Registered downstream AI module: '{module_name}'")

    def execute_pipeline(self) -> Any:
        """Executes full intelligence processing pipeline and returns normalized state."""
        logger.info("Executing Climate Intelligence pipeline...")
        intel_state = self.engine.generate_intelligence_state()
        logger.info("Pipeline execution complete.")
        return intel_state

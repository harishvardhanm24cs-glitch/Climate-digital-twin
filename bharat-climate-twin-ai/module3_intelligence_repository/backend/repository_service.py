import datetime
from typing import Dict, Any, Optional
from module3_intelligence_repository.backend.repository_cache import RepositoryCache
from module3_intelligence_repository.backend.analysis_repository import AnalysisRepository
from module3_intelligence_repository.backend.feature_repository import FeatureRepository
from module3_intelligence_repository.backend.indices_repository import IndicesRepository
from module3_intelligence_repository.backend.anomaly_repository import AnomalyRepository
from module3_intelligence_repository.backend.repository_logger import setup_repository_logger
from module3_intelligence_repository.backend.repository_config import CACHE_TTL_SECONDS

logger = setup_repository_logger("repository_service")


class ClimateRepositoryService:
    """
    Climate Repository Service (Module 3 – Phase 3.5).
    Public API serving downstream modules (4/5/6) with zero SQL.
    """

    def __init__(self, snapshot: Optional[Dict[str, Any]] = None):
        self._cache = RepositoryCache()
        self._analysis = AnalysisRepository()
        self._features = FeatureRepository()
        self._indices = IndicesRepository()
        self._anomalies = AnomalyRepository()
        # Accept a pre-built snapshot dict (from manager)
        self._snapshot = snapshot or {}
        logger.info("ClimateRepositoryService initialised.")

    # ─────────────────────────────────────────────────────────────
    # Analysis APIs
    # ─────────────────────────────────────────────────────────────

    def getCurrentAnalysis(self) -> Dict[str, Any]:
        cached = self._cache.get("current_analysis")
        if cached:
            return cached
        data = self._snapshot.get("analysis") or self._analysis.get_all()
        self._cache.set("current_analysis", data, CACHE_TTL_SECONDS)
        return data

    def getHistoricalAnalysis(self) -> Dict[str, Any]:
        return self._analysis.get_trend_analysis()

    def getRegionalSummary(self) -> Dict[str, Any]:
        return self._analysis.get_regional_analysis()

    # ─────────────────────────────────────────────────────────────
    # Feature APIs
    # ─────────────────────────────────────────────────────────────

    def getCurrentFeatures(self) -> Dict[str, Any]:
        cached = self._cache.get("current_features")
        if cached:
            return cached
        data = self._snapshot.get("features") or self._features.get_all()
        self._cache.set("current_features", data, CACHE_TTL_SECONDS)
        return data

    # ─────────────────────────────────────────────────────────────
    # Indices APIs
    # ─────────────────────────────────────────────────────────────

    def getCurrentIndices(self) -> Dict[str, Any]:
        cached = self._cache.get("current_indices")
        if cached:
            return cached
        data = self._snapshot.get("indices") or self._indices.get_all()
        self._cache.set("current_indices", data, CACHE_TTL_SECONDS)
        return data

    # ─────────────────────────────────────────────────────────────
    # Anomaly APIs
    # ─────────────────────────────────────────────────────────────

    def getCurrentAnomalies(self) -> Dict[str, Any]:
        cached = self._cache.get("current_anomalies")
        if cached:
            return cached
        data = self._snapshot.get("anomalies") or self._anomalies.get_all()
        self._cache.set("current_anomalies", data, CACHE_TTL_SECONDS)
        return data

    # ─────────────────────────────────────────────────────────────
    # District & Metadata APIs
    # ─────────────────────────────────────────────────────────────

    def getDistrictSummary(self) -> Dict[str, Any]:
        return self._indices.get_district_indices()

    def getMetadata(self) -> Dict[str, Any]:
        return self._snapshot.get("metadata", {})

    def getCacheStatus(self) -> Dict[str, Any]:
        return self._cache.get_status()

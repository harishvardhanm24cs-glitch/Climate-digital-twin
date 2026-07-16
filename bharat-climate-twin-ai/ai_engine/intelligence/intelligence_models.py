import datetime
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ValidationIssue:
    grid_id: str
    field_name: str
    issue_type: str
    message: str
    severity: str = "WARNING"  # WARNING or CRITICAL

    def to_dict(self) -> Dict[str, Any]:
        return {
            "grid_id": self.grid_id,
            "field_name": self.field_name,
            "issue_type": self.issue_type,
            "message": self.message,
            "severity": self.severity
        }

@dataclass
class ValidationReport:
    timestamp: str
    total_grids_validated: int
    passed_count: int
    failed_count: int
    issues: List[ValidationIssue] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "total_grids_validated": self.total_grids_validated,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "issues": [issue.to_dict() for issue in self.issues]
        }

@dataclass
class StateQualityMetrics:
    state_quality_score: float
    freshness_score: float
    completeness_score: float
    consistency_score: float
    confidence_score: float
    overall_readiness_score: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "state_quality_score": round(self.state_quality_score, 4),
            "freshness_score": round(self.freshness_score, 4),
            "completeness_score": round(self.completeness_score, 4),
            "consistency_score": round(self.consistency_score, 4),
            "confidence_score": round(self.confidence_score, 4),
            "overall_readiness_score": round(self.overall_readiness_score, 4)
        }

@dataclass
class IntelligenceMetadata:
    generated_at: str
    version: str
    grid_count: int
    execution_environment: str = "Production"
    spatial_extent: str = "India (All Climate Zones)"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "version": self.version,
            "grid_count": self.grid_count,
            "execution_environment": self.execution_environment,
            "spatial_extent": self.spatial_extent
        }

@dataclass
class IntelligenceState:
    metadata: IntelligenceMetadata
    statistics: Dict[str, Any]
    quality_metrics: StateQualityMetrics
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata.to_dict(),
            "statistics": self.statistics,
            "quality_metrics": self.quality_metrics.to_dict(),
            "timestamp": self.timestamp
        }

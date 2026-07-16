import datetime
from typing import Dict, Any

class TemporalReadinessAssessment:
    """Assess historical data coverage and time continuity requirements for AI training."""

    MIN_DAYS_HISTORY = 30  # Minimum historical window required

    @staticmethod
    def assess(metadata_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        ts_str = metadata_snapshot.get("timestamp", "") if metadata_snapshot else ""
        issues = []

        # Try parsing the repository timestamp
        snapshot_age_seconds = None
        if ts_str:
            try:
                ts = datetime.datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                now = datetime.datetime.now(datetime.timezone.utc)
                snapshot_age_seconds = (now - ts).total_seconds()
            except (ValueError, TypeError):
                issues.append("Repository timestamp is unparseable.")
        else:
            issues.append("Repository metadata timestamp is missing.")

        # Check if snapshot is fresh enough (< 24 hours old)
        freshness_ok = snapshot_age_seconds is not None and snapshot_age_seconds < 86400
        if not freshness_ok:
            issues.append("Repository snapshot is older than 24 hours.")

        # Historical window check (from lineage info)
        lineage = metadata_snapshot.get("lineage", {}) if metadata_snapshot else {}
        has_lineage = bool(lineage)
        if not has_lineage:
            issues.append("Lineage information is absent — historical provenance unverifiable.")

        score = 100.0
        if not freshness_ok:
            score -= 20.0
        if not has_lineage:
            score -= 10.0
        score = max(0.0, round(score, 2))

        return {
            "snapshot_age_seconds": snapshot_age_seconds,
            "freshness_ok": freshness_ok,
            "lineage_present": has_lineage,
            "issues": issues,
            "score": score,
            "status": "PASS" if score >= 80.0 else "DEGRADED"
        }

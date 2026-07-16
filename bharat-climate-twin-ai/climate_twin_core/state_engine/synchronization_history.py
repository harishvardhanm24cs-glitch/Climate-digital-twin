import os
import json
import glob
import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("synchronization_history")

HISTORY_DIR = os.path.abspath("logs/sync_history")


@dataclass
class SyncRecord:
    """
    Immutable record of a single synchronization cycle.
    """
    sync_id: str
    timestamp: str
    date: str
    status: str                    # SUCCESS | FAILED
    added: int
    updated: int
    unchanged: int
    removed: int
    duration_seconds: float
    added_grids: List[str] = field(default_factory=list)
    updated_grids: List[str] = field(default_factory=list)
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SynchronizationHistory:
    """
    Synchronization History Store (Module 2 – Phase 2.3).
    Persists every sync cycle as a JSON record in logs/sync_history/,
    and provides query methods for audit reporting.
    """

    def __init__(self, history_dir: str = HISTORY_DIR):
        self._dir = os.path.abspath(history_dir)
        os.makedirs(self._dir, exist_ok=True)
        logger.info(f"Synchronization history store initialised at [{self._dir}]")

    # ──────────────────────────────────────────────
    # Write
    # ──────────────────────────────────────────────

    def record(self, rec: SyncRecord) -> str:
        """Persist a SyncRecord to disk and return its file path."""
        filename = f"sync_{rec.date}_{rec.sync_id}.json"
        path = os.path.join(self._dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rec.to_dict(), f, indent=4)
        logger.info(f"Sync record persisted → [{path}]")
        return path

    # ──────────────────────────────────────────────
    # Read
    # ──────────────────────────────────────────────

    def load_all(self) -> List[SyncRecord]:
        """Load and return all historical SyncRecords, newest first."""
        records: List[SyncRecord] = []
        for path in glob.glob(os.path.join(self._dir, "sync_*.json")):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                records.append(SyncRecord(**data))
            except Exception as exc:
                logger.warning(f"Skipping unreadable history file {path}: {exc}")
        records.sort(key=lambda r: r.timestamp, reverse=True)
        return records

    def last(self) -> Optional[SyncRecord]:
        """Return the most recent SyncRecord or None."""
        history = self.load_all()
        return history[0] if history else None

    # ──────────────────────────────────────────────
    # Aggregate
    # ──────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        """Return aggregate metrics across all historical sync runs."""
        records = self.load_all()
        total = len(records)
        if total == 0:
            return {"total_runs": 0, "successful": 0, "failed": 0, "success_rate_pct": 0.0}

        successful = sum(1 for r in records if r.status == "SUCCESS")
        return {
            "total_runs": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate_pct": round(successful / total * 100, 2),
            "total_grids_added": sum(r.added for r in records),
            "total_grids_updated": sum(r.updated for r in records),
            "avg_duration_ms": round(
                sum(r.duration_seconds for r in records) / total * 1000, 2
            ),
            "last_sync_timestamp": records[0].timestamp if records else None
        }

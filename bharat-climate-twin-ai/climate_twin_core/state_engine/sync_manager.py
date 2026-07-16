import os
import sys
import json
import uuid
import time
import datetime
from typing import Dict, Any

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.change_detector import ChangeDetector
from climate_twin_core.state_engine.synchronization_history import SynchronizationHistory, SyncRecord
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("sync_manager")


class SyncManager:
    """
    Sync Manager (Module 2 – Phase 2.3).
    Orchestrates the full Digital Twin synchronization lifecycle:
      1. Detect changes via ChangeDetector
      2. Apply incremental updates to affected grid cells only
      3. Persist every cycle to SynchronizationHistory
      4. Generate sync_report.json in reports/
    """

    def __init__(self):
        self.detector = ChangeDetector()
        self.history = SynchronizationHistory()
        self._active_states: Dict[str, StateSnapshot] = {}

    # ──────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────

    def _build_baseline(self, ts: datetime.datetime) -> None:
        """Simulate the Digital Twin's pre-sync active state."""
        baseline = [
            StateSnapshot("TN_0800_7600", ts, 14.5, 33.8, 23.5, 0.8, "CURRENT"),
            StateSnapshot("TN_0825_7625", ts, 21.4, 34.2, 25.0, 1.2, "CURRENT"),
            StateSnapshot("TN_1100_7800", ts, 45.0, 38.5, 26.0, 2.1, "CURRENT"),
            StateSnapshot("TN_1325_8025", ts, 0.0,  33.0, 22.5, 0.5, "CURRENT"),
        ]
        self._active_states = {s.grid_id: s for s in baseline}
        logger.info(f"Baseline Digital Twin loaded: {len(self._active_states)} grid cells.")

    def _build_incoming(self, ts: datetime.datetime) -> Dict[str, StateSnapshot]:
        """Simulate new observations arriving from the Climate Repository."""
        incoming = [
            StateSnapshot("TN_0800_7600", ts, 32.1, 33.8, 23.5, 0.8, "CURRENT"),  # rainfall changed
            StateSnapshot("TN_0825_7625", ts, 21.4, 34.2, 25.0, 1.2, "CURRENT"),  # unchanged
            StateSnapshot("TN_1100_7800", ts, 62.0, 41.0, 27.5, 2.8, "WARNING"),  # temp + risk changed
            StateSnapshot("TN_1325_8025", ts, 0.0,  33.0, 22.5, 0.5, "CURRENT"),  # unchanged
            StateSnapshot("TN_1350_8050", ts, 5.5,  36.0, 24.0, 1.0, "CURRENT"),  # new grid cell
        ]
        return {s.grid_id: s for s in incoming}

    # ──────────────────────────────────────────────────────────────
    # Core pipeline
    # ──────────────────────────────────────────────────────────────

    def synchronize(self) -> Dict[str, Any]:
        """
        Run one full synchronization cycle and return the event summary.
        """
        sync_id = uuid.uuid4().hex[:8]
        ts = datetime.datetime.now(datetime.timezone.utc)
        today = ts.date()
        t0 = time.perf_counter()

        logger.info(f"[{sync_id}] Digital Twin Synchronization cycle starting ({today})...")

        # 1. Load twin baseline and incoming observations
        self._build_baseline(ts)
        incoming = self._build_incoming(ts)

        # 2. Detect changes
        changeset = self.detector.detect(self._active_states, incoming)

        # 3. Apply incremental updates
        added_ids, updated_ids = [], []

        for snap in changeset.added:
            snap.version = 1
            self._active_states[snap.grid_id] = snap
            added_ids.append(snap.grid_id)
            logger.info(f"  [+] Added  : {snap.grid_id}")

        for existing, new_snap in changeset.updated:
            resolved = existing.clone_with_update(
                rainfall=new_snap.rainfall,
                max_temperature=new_snap.max_temperature,
                min_temperature=new_snap.min_temperature,
                risk_score=new_snap.risk_score,
                timestamp=new_snap.timestamp
            )
            self._active_states[existing.grid_id] = resolved
            updated_ids.append(existing.grid_id)
            logger.info(f"  [~] Updated: {existing.grid_id} → v{resolved.version}")

        for snap in changeset.removed:
            self._active_states.pop(snap.grid_id, None)
            logger.info(f"  [-] Removed: {snap.grid_id}")

        duration = round(time.perf_counter() - t0, 6)

        # 4. Persist sync record
        rec = SyncRecord(
            sync_id=sync_id,
            timestamp=ts.isoformat().replace("+00:00", "Z"),
            date=today.isoformat(),
            status="SUCCESS",
            added=len(added_ids),
            updated=len(updated_ids),
            unchanged=len(changeset.unchanged),
            removed=len(changeset.removed),
            duration_seconds=duration,
            added_grids=added_ids,
            updated_grids=updated_ids
        )
        self.history.record(rec)

        # 5. Export sync_report.json
        reports_dir = os.path.abspath("reports")
        os.makedirs(reports_dir, exist_ok=True)
        report_path = os.path.join(reports_dir, "sync_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump({
                **rec.to_dict(),
                "history_summary": self.history.summary()
            }, f, indent=4)

        logger.info(
            f"[{sync_id}] Sync complete in {duration * 1000:.2f} ms — "
            f"Added: {len(added_ids)}, Updated: {len(updated_ids)}, "
            f"Unchanged: {len(changeset.unchanged)}, Removed: {len(changeset.removed)}"
        )
        return rec.to_dict()


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    manager = SyncManager()
    manager.synchronize()
    print("Digital Twin Synchronization Ready")


if __name__ == "__main__":
    run_standalone_demo()

import os
import time
import uuid
import json
import logging
from datetime import datetime, date, timezone
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.sync_monitor import SyncMonitor

logger = logging.getLogger("climate_database")

@dataclass
class StateDiff:
    """
    Represents the delta between the active Digital Twin state and PostgreSQL database.
    """
    added: List[StateSnapshot]
    removed: List[StateSnapshot]
    updated: List[Tuple[StateSnapshot, StateSnapshot]]  # (twin_snapshot, db_snapshot)
    unchanged: List[StateSnapshot]

    def has_changes(self) -> bool:
        """Returns True if there are additions, removals, or updates."""
        return len(self.added) > 0 or len(self.removed) > 0 or len(self.updated) > 0


class StateSyncEngine:
    """
    Orchestrates synchronization, change detection, conflict resolution,
    incremental updates, and rollback capabilities between Digital Twin and PostgreSQL.
    """
    def __init__(
        self,
        state_manager: StateManager,
        repository: StateRepository,
        monitor: Optional[SyncMonitor] = None
    ):
        self.state_manager = state_manager
        self.repository = repository
        self.monitor = monitor or SyncMonitor()

    def detect_changes(self, date_val: date) -> StateDiff:
        """
        Compares Digital Twin active states against PostgreSQL database observations for a date.
        Returns a StateDiff object containing the classified differences.
        """
        logger.info(f"Detecting changes between Digital Twin and PostgreSQL for date: {date_val}")
        
        # 1. Fetch DB states for date_val
        db_snapshots = self.repository.get_latest_state(date_val)
        db_map = {snap.grid_id: snap for snap in db_snapshots}

        # 2. Fetch Twin active states for date_val
        twin_snapshots = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]
        twin_map = {snap.grid_id: snap for snap in twin_snapshots}

        added: List[StateSnapshot] = []
        removed: List[StateSnapshot] = []
        updated: List[Tuple[StateSnapshot, StateSnapshot]] = []
        unchanged: List[StateSnapshot] = []

        # 3. Classify additions and updates/unchanged (using DB as base)
        for grid_id, db_snap in db_map.items():
            if grid_id not in twin_map:
                added.append(db_snap)
            else:
                twin_snap = twin_map[grid_id]
                if twin_snap.has_changes(db_snap):
                    updated.append((twin_snap, db_snap))
                else:
                    unchanged.append(twin_snap)

        # 4. Classify removals (in twin but missing in DB)
        for grid_id, twin_snap in twin_map.items():
            if grid_id not in db_map:
                removed.append(twin_snap)

        logger.info(
            f"Change detection complete. "
            f"Added: {len(added)}, Removed: {len(removed)}, "
            f"Updated: {len(updated)}, Unchanged: {len(unchanged)}"
        )
        
        return StateDiff(
            added=added,
            removed=removed,
            updated=updated,
            unchanged=unchanged
        )

    def resolve_conflict(
        self,
        twin_snap: StateSnapshot,
        db_snap: StateSnapshot,
        strategy: str
    ) -> StateSnapshot:
        """
        Resolves conflicts between mismatched twin and database snapshots.
        Supports 'db_wins' and 'twin_wins' strategies.
        """
        if strategy == "db_wins":
            # Clone twin snapshot with DB data and increment version
            return twin_snap.clone_with_update(
                rainfall=db_snap.rainfall,
                max_temperature=db_snap.max_temperature,
                min_temperature=db_snap.min_temperature,
                risk_score=db_snap.risk_score,
                timestamp=db_snap.timestamp
            )
        elif strategy == "twin_wins":
            # Twin snapshot remains unchanged (will be written back to DB)
            return twin_snap
        else:
            raise ValueError(f"Unknown conflict resolution strategy: '{strategy}'")

    def apply_incremental_update(
        self,
        date_val: date,
        conflict_strategy: str = "db_wins"
    ) -> Dict[str, Any]:
        """
        Performs an incremental synchronization. Computes deltas, backs up pre-sync state,
        resolves conflicts, updates state manager & DB, logs execution, and returns a summary.
        """
        if conflict_strategy not in ("db_wins", "twin_wins"):
            raise ValueError(f"Invalid conflict strategy: '{conflict_strategy}'")

        sync_id = str(uuid.uuid4())
        start_time = time.perf_counter()
        date_str = date_val.isoformat()
        
        logger.info(f"Starting state synchronization run '{sync_id}' for {date_str} (Strategy: {conflict_strategy})")

        # 1. Detect changes
        diff = self.detect_changes(date_val)
        
        # Get active twin states before changes
        twin_states_before = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]

        # 2. Save pre-sync backup file for potential rollbacks
        pre_sync_file = os.path.join(self.monitor.log_dir, f"pre_sync_{sync_id}.json")
        try:
            pre_sync_data = {
                "sync_id": sync_id,
                "date": date_str,
                "active_states": StateSerializer.serialize_batch(twin_states_before)
            }
            with open(pre_sync_file, "w", encoding="utf-8") as f:
                json.dump(pre_sync_data, f, indent=4)
            logger.info(f"Pre-sync snapshot archived to: {pre_sync_file}")
        except Exception as e:
            logger.error(f"Failed to create pre-sync snapshot backup: {str(e)}")
            raise

        event_data: Dict[str, Any] = {}
        try:
            # 3. Apply additions: insert DB snapshots into State Manager
            for snap in diff.added:
                # Add to manager active states, setting version to 1 as it is new to the twin
                snap.version = 1
                self.state_manager.active_states[snap.grid_id] = snap

            # 4. Apply removals: remove missing grid cells from State Manager
            for snap in diff.removed:
                if snap.grid_id in self.state_manager.active_states:
                    del self.state_manager.active_states[snap.grid_id]

            # 5. Apply updates: resolve conflicts
            for twin_snap, db_snap in diff.updated:
                resolved_snap = self.resolve_conflict(twin_snap, db_snap, conflict_strategy)
                
                if conflict_strategy == "db_wins":
                    # Update state manager's active states
                    self.state_manager.active_states[resolved_snap.grid_id] = resolved_snap
                elif conflict_strategy == "twin_wins":
                    # DB wins strategy leaves twin as is, but twin_wins requires writing twin's state back to DB
                    self.repository.save_state(twin_snap)

            duration = round(time.perf_counter() - start_time, 4)
            
            # 6. Log successful sync event
            event_data = {
                "sync_id": sync_id,
                "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "date": date_str,
                "strategy": conflict_strategy,
                "status": "SUCCESS",
                "counts": {
                    "added": len(diff.added),
                    "removed": len(diff.removed),
                    "updated": len(diff.updated),
                    "unchanged": len(diff.unchanged)
                },
                "changes": {
                    "added": [s.grid_id for s in diff.added],
                    "removed": [s.grid_id for s in diff.removed],
                    "updated": [
                        {
                            "grid_id": twin_snap.grid_id,
                            "twin_before": StateSerializer.serialize_snapshot(twin_snap),
                            "db": StateSerializer.serialize_snapshot(db_snap),
                            "resolved": StateSerializer.serialize_snapshot(
                                self.state_manager.active_states[twin_snap.grid_id] 
                                if conflict_strategy == "db_wins" else twin_snap
                            )
                        }
                        for twin_snap, db_snap in diff.updated
                    ]
                },
                "duration_seconds": duration,
                "error": None
            }
            self.monitor.log_sync_event(event_data)
            logger.info(f"Synchronization run '{sync_id}' completed successfully in {duration}s.")
            return event_data

        except Exception as e:
            duration = round(time.perf_counter() - start_time, 4)
            logger.error(f"Synchronization run '{sync_id}' failed: {str(e)}")
            
            # Log failed sync event
            event_data = {
                "sync_id": sync_id,
                "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "date": date_str,
                "strategy": conflict_strategy,
                "status": "FAILED",
                "counts": {
                    "added": 0,
                    "removed": 0,
                    "updated": 0,
                    "unchanged": 0
                },
                "changes": {
                    "added": [],
                    "removed": [],
                    "updated": []
                },
                "duration_seconds": duration,
                "error": str(e)
            }
            self.monitor.log_sync_event(event_data)
            raise

    def rollback(self, sync_id: str) -> bool:
        """
        Reverts both Digital Twin state and PostgreSQL changes to their pre-sync status.
        Uses the pre-sync snapshot backup and the sync event log for the given sync_id.
        """
        logger.info(f"Initiating rollback for synchronization run '{sync_id}'")
        
        pre_sync_file = os.path.join(self.monitor.log_dir, f"pre_sync_{sync_id}.json")
        
        # 1. Read pre-sync snapshot
        if not os.path.exists(pre_sync_file):
            logger.error(f"Cannot perform rollback: pre-sync file not found at {pre_sync_file}")
            return False

        try:
            with open(pre_sync_file, "r", encoding="utf-8") as f:
                pre_sync_data = json.load(f)
            
            date_str = pre_sync_data["date"]
            sync_date = date.fromisoformat(date_str)
            
            # Deserialize pre-sync active states
            pre_sync_snapshots = StateSerializer.deserialize_batch(pre_sync_data["active_states"])
            pre_sync_map = {snap.grid_id: snap for snap in pre_sync_snapshots}

            # Find matching log file to see which strategy was used and what DB changed
            log_pattern = os.path.join(self.monitor.log_dir, f"sync_*_{sync_id}.json")
            import glob
            log_files = glob.glob(log_pattern)
            
            sync_log = None
            if log_files and os.path.exists(log_files[0]):
                with open(log_files[0], "r", encoding="utf-8") as f:
                    sync_log = json.load(f)

            # 2. Restore Database records if strategy was twin_wins
            if sync_log and sync_log.get("status") == "SUCCESS":
                strategy = sync_log.get("strategy")
                if strategy == "twin_wins":
                    logger.info("Restoring PostgreSQL database records from pre-sync values...")
                    updated_records = sync_log.get("changes", {}).get("updated", [])
                    for up_rec in updated_records:
                        db_snapshot_data = up_rec["db"]
                        db_snap = StateSerializer.deserialize_snapshot(db_snapshot_data)
                        self.repository.save_state(db_snap)
            
            # 3. Restore State Manager active states
            # First, clean active states for this date that were not in pre-sync state
            current_active_keys = list(self.state_manager.active_states.keys())
            for grid_id in current_active_keys:
                snap = self.state_manager.active_states[grid_id]
                if snap.timestamp.date() == sync_date:
                    if grid_id not in pre_sync_map:
                        # This grid cell was added during sync, remove it
                        del self.state_manager.active_states[grid_id]
            
            # Now update/restore active states with pre-sync values
            for grid_id, snap in pre_sync_map.items():
                self.state_manager.active_states[grid_id] = snap

            logger.info(f"Rollback for synchronization run '{sync_id}' completed successfully.")
            return True
            
        except Exception as e:
            logger.error(f"Rollback failed for sync_id '{sync_id}': {str(e)}")
            return False

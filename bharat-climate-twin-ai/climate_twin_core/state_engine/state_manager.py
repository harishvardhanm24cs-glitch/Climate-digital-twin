import os
import json
import datetime
import logging
from typing import Dict, Any, List, Optional
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_repository import StateRepository

logger = logging.getLogger("climate_database")

class StateManager:
    """
    Manages active climate states, performs state refreshes from repository,
    resolves version changes, and handles JSON state serialization and history archival.
    """
    def __init__(self, repository: StateRepository):
        self.repository = repository
        self.active_states: Dict[str, StateSnapshot] = {}
        # Track active manager/pipeline schema version
        self.engine_version = "1.1"

    def refresh_states(self, date_val: datetime.date) -> int:
        """
        Refreshes active states from the database for the given date.
        Increments grid snapshot versions if values changed.
        Returns the count of refreshed grid cells.
        """
        logger.info(f"Refreshing climate states for date: {date_val}")
        new_snapshots = self.repository.get_latest_state(date_val)
        refreshed_count = 0
        
        for new_snap in new_snapshots:
            grid_id = new_snap.grid_id
            if grid_id not in self.active_states:
                # First time tracking this grid in the manager
                self.active_states[grid_id] = new_snap
            else:
                # Grid exists, check for changes
                existing_snap = self.active_states[grid_id]
                if existing_snap.has_changes(new_snap):
                    # Meteorological values changed, increment version
                    updated_snap = existing_snap.clone_with_update(
                        rainfall=new_snap.rainfall,
                        max_temperature=new_snap.max_temperature,
                        min_temperature=new_snap.min_temperature,
                        risk_score=new_snap.risk_score,
                        timestamp=new_snap.timestamp
                    )
                    self.active_states[grid_id] = updated_snap
                    logger.debug(f"Grid '{grid_id}' updated to version {updated_snap.version}")
                else:
                    # No changes, update the timestamp/last_updated
                    # keeping the same version
                    updated_snap = existing_snap.clone_with_update(
                        timestamp=new_snap.timestamp
                    )
                    # Force keep existing version to prevent false updates
                    updated_snap.version = existing_snap.version
                    self.active_states[grid_id] = updated_snap
            refreshed_count += 1
            
        logger.info(f"Refresh completed. Processed {refreshed_count} grid cells.")
        return refreshed_count

    def get_current_state(self) -> List[StateSnapshot]:
        """
        Returns a list of all active StateSnapshots.
        """
        return list(self.active_states.values())

    def export_current_state(self, output_path: str):
        """
        Exports the current active states to a JSON file (current_state.json).
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        
        compiled_time = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        serialized_grids = StateSerializer.serialize_batch(self.get_current_state())
        
        # Naming date meta field based on first grid date if available
        snapshot_date = "N/A"
        if self.active_states:
            first_snap = next(iter(self.active_states.values()))
            snapshot_date = first_snap.timestamp.date().isoformat()
            
        output_data = {
            "meta": {
                "engine_version": self.engine_version,
                "compiled_at": compiled_time,
                "snapshot_date": snapshot_date,
                "total_grid_cells": len(serialized_grids)
            },
            "grids": serialized_grids
        }
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=4)
        logger.info(f"Exported current state JSON to: {output_path}")

    def archive_history(self, history_dir: str, date_val: datetime.date) -> str:
        """
        Archives the current states into state_history/ folder with dynamic versioning.
        Saves as: state_snapshot_<date_str>_v<archive_version>.json
        """
        os.makedirs(history_dir, exist_ok=True)
        date_str = date_val.isoformat()
        
        # Find next available archive version number for this date
        archive_version = 1
        while True:
            file_name = f"state_snapshot_{date_str}_v{archive_version}.json"
            full_path = os.path.join(history_dir, file_name)
            if not os.path.exists(full_path):
                break
            archive_version += 1
            
        target_path = os.path.join(history_dir, f"state_snapshot_{date_str}_v{archive_version}.json")
        
        # Compile archive payload
        compiled_time = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        serialized_grids = StateSerializer.serialize_batch(self.get_current_state())
        
        archive_data = {
            "meta": {
                "engine_version": self.engine_version,
                "archive_time": compiled_time,
                "snapshot_date": date_str,
                "archive_version": archive_version,
                "total_grid_cells": len(serialized_grids)
            },
            "grids": serialized_grids
        }
        
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(archive_data, f, indent=4)
        logger.info(f"Archived state snapshot history to: {target_path}")
        
        return target_path

def run_standalone_demo():
    from unittest.mock import MagicMock
    mock_repo = MagicMock()
    now_ts = datetime.datetime.now(datetime.timezone.utc)
    mock_snaps = [
        StateSnapshot("TN_00425", now_ts, 21.4, 34.2, 25.0, 1.2, "CURRENT"),
        StateSnapshot("IN_GRID_1300_8025", now_ts, 14.5, 34.2, 24.1, 1.0, "CURRENT")
    ]
    mock_repo.get_latest_state.return_value = mock_snaps
    manager = StateManager(mock_repo)
    manager.refresh_states(now_ts.date())
    manager.export_current_state("current_state.json")
    print("Climate State Engine Ready")

if __name__ == "__main__":
    run_standalone_demo()

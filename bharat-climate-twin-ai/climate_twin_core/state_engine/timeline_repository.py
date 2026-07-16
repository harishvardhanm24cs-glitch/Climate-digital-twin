import os
import json
import glob
import datetime
from typing import List, Dict, Any, Optional
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("timeline_repository")

DEFAULT_TIMELINE_DIR = os.path.abspath("state_history/timeline")


class TimelineRepository:
    """
    Timeline Repository (Module 2 – Phase 2.4).
    Handles file-system operations for loading, saving, and auditing historical checkpoints 
    and deltas under state_history/timeline/.
    """

    def __init__(self, timeline_dir: str = DEFAULT_TIMELINE_DIR):
        self.timeline_dir = os.path.abspath(timeline_dir)
        os.makedirs(self.timeline_dir, exist_ok=True)
        logger.info(f"Timeline Repository initialised at [{self.timeline_dir}]")

    def save_checkpoint(self, date_val: datetime.date, snapshots: List[StateSnapshot]) -> str:
        """Serialize and save a full checkpoint snapshot to disk."""
        filename = f"timeline_checkpoint_{date_val.isoformat()}.json"
        path = os.path.join(self.timeline_dir, filename)
        payload = {
            "date": date_val.isoformat(),
            "type": "checkpoint",
            "snapshots": StateSerializer.serialize_batch(snapshots)
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4)
        logger.info(f"Checkpoint saved for {date_val} → [{path}]")
        return path

    def save_delta(
        self,
        date_val: datetime.date,
        added: List[Dict[str, Any]],
        removed: List[str],
        updated: List[Dict[str, Any]]
    ) -> str:
        """Serialize and save a delta update to disk."""
        filename = f"timeline_delta_{date_val.isoformat()}.json"
        path = os.path.join(self.timeline_dir, filename)
        payload = {
            "date": date_val.isoformat(),
            "type": "delta",
            "added": added,
            "removed": removed,
            "updated": updated
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4)
        logger.info(f"Delta saved for {date_val} (add:{len(added)}, rm:{len(removed)}, upd:{len(updated)}) → [{path}]")
        return path

    def get_saved_dates(self) -> List[datetime.date]:
        """Scan the timeline directory and return all unique snapshot dates, sorted ascending."""
        checkpoint_pattern = os.path.join(self.timeline_dir, "timeline_checkpoint_*.json")
        delta_pattern = os.path.join(self.timeline_dir, "timeline_delta_*.json")
        
        files = glob.glob(checkpoint_pattern) + glob.glob(delta_pattern)
        dates = []
        for f in files:
            name = os.path.basename(f)
            parts = name.split("_")
            if len(parts) >= 3:
                date_str = parts[-1].replace(".json", "")
                try:
                    dates.append(datetime.date.fromisoformat(date_str))
                except ValueError:
                    continue
        dates = sorted(list(set(dates)))
        return dates

    def load_checkpoint(self, date_val: datetime.date) -> Optional[List[StateSnapshot]]:
        """Load and deserialize a full checkpoint file if it exists."""
        filename = f"timeline_checkpoint_{date_val.isoformat()}.json"
        path = os.path.join(self.timeline_dir, filename)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return StateSerializer.deserialize_batch(data["snapshots"])
        except Exception as e:
            logger.error(f"Error loading checkpoint for {date_val}: {e}")
            return None

    def load_delta(self, date_val: datetime.date) -> Optional[Dict[str, Any]]:
        """Load raw delta update file data if it exists."""
        filename = f"timeline_delta_{date_val.isoformat()}.json"
        path = os.path.join(self.timeline_dir, filename)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading delta for {date_val}: {e}")
            return None

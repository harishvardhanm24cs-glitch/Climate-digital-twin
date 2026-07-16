import os
import json
import logging
import glob
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

logger = logging.getLogger("climate_database")

class SyncMonitor:
    """
    Handles structured logging and metrics for state synchronization events.
    Saves synchronization audit trails to JSON files and provides historical summaries.
    """
    def __init__(self, log_dir: str = "logs/sync_logs"):
        self.log_dir = os.path.abspath(log_dir)
        os.makedirs(self.log_dir, exist_ok=True)

    def log_sync_event(self, event_data: Dict[str, Any]) -> str:
        """
        Serializes and saves a synchronization event to a JSON file.
        Returns the path of the generated log file.
        """
        sync_id = event_data.get("sync_id", "unknown_id")
        date_str = event_data.get("date", datetime.now(timezone.utc).date().isoformat())
        
        file_name = f"sync_{date_str}_{sync_id}.json"
        file_path = os.path.join(self.log_dir, file_name)
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(event_data, f, indent=4)
            logger.info(f"Sync event logged to: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to write sync log file {file_path}: {str(e)}")
            raise

    def get_sync_history(self) -> List[Dict[str, Any]]:
        """
        Reads and returns all historical synchronization events, sorted by timestamp descending.
        """
        pattern = os.path.join(self.log_dir, "sync_*.json")
        log_files = glob.glob(pattern)
        
        events = []
        for file_path in log_files:
            # Skip any files that are pre-sync backups
            if "pre_sync" in os.path.basename(file_path):
                continue
                
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    event = json.load(f)
                    events.append(event)
            except Exception as e:
                logger.warning(f"Failed to read/parse sync log file {file_path}: {str(e)}")
                
        # Sort by timestamp descending
        events.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return events

    def get_last_sync_status(self) -> Optional[Dict[str, Any]]:
        """
        Returns the status of the most recent synchronization event, or None if no logs exist.
        """
        history = self.get_sync_history()
        return history[0] if history else None

    def report_summary(self) -> Dict[str, Any]:
        """
        Aggregates metrics over all historical synchronization runs.
        """
        history = self.get_sync_history()
        total_runs = len(history)
        
        if total_runs == 0:
            return {
                "total_runs": 0,
                "successful_runs": 0,
                "failed_runs": 0,
                "success_rate_percent": 0.0,
                "total_grids_added": 0,
                "total_grids_updated": 0,
                "total_grids_removed": 0,
                "last_run_timestamp": None
            }
            
        successful_runs = sum(1 for e in history if e.get("status") == "SUCCESS")
        failed_runs = total_runs - successful_runs
        
        total_added = 0
        total_updated = 0
        total_removed = 0
        
        for e in history:
            counts = e.get("counts", {})
            total_added += counts.get("added", 0)
            total_updated += counts.get("updated", 0)
            total_removed += counts.get("removed", 0)
            
        success_rate = (successful_runs / total_runs) * 100.0
        
        return {
            "total_runs": total_runs,
            "successful_runs": successful_runs,
            "failed_runs": failed_runs,
            "success_rate_percent": round(success_rate, 2),
            "total_grids_added": total_added,
            "total_grids_updated": total_updated,
            "total_grids_removed": total_removed,
            "last_run_timestamp": history[0].get("timestamp")
        }

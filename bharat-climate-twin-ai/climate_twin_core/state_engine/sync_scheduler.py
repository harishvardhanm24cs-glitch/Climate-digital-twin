import logging
import threading
import time
from datetime import date, datetime, timezone
from typing import Dict, Any, Optional

from climate_twin_core.state_engine.sync_engine import StateSyncEngine

logger = logging.getLogger("climate_database")

class SyncScheduler:
    """
    Manages the scheduling configuration and trigger hooks for state synchronization.
    Supports single execution runs and hourly schedules (architecture-ready for cron/APscheduler).
    """
    def __init__(self, sync_engine: StateSyncEngine):
        self.sync_engine = sync_engine
        self.hourly_scheduled = False
        self.conflict_strategy = "db_wins"
        self.target_date: Optional[date] = None
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

    def run_once(self, date_val: date, conflict_strategy: str = "db_wins") -> Dict[str, Any]:
        """
        Executes a single immediate synchronization process.
        """
        logger.info(f"SyncScheduler: Executing single immediate sync run for date: {date_val}")
        return self.sync_engine.apply_incremental_update(date_val, conflict_strategy)

    def schedule_hourly_sync(self, date_val: Optional[date] = None, conflict_strategy: str = "db_wins"):
        """
        Registers configuration for hourly synchronization.
        Does not automatically start a background execution loop (future integration point).
        """
        self.hourly_scheduled = True
        self.conflict_strategy = conflict_strategy
        self.target_date = date_val
        
        target_desc = date_val.isoformat() if date_val else "current date (dynamic)"
        logger.info(
            f"SyncScheduler: Hourly synchronization registered. "
            f"Target date: {target_desc}, Conflict strategy: {conflict_strategy}. "
            f"Ready for background scheduler integration."
        )

    def start(self, interval_seconds: float = 3600.0):
        """
        Starts an optional background thread loop for execution.
        Designed for testing and local integration validation.
        """
        if self._thread and self._thread.is_alive():
            logger.warning("SyncScheduler background loop is already running.")
            return

        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._scheduler_loop,
            args=(interval_seconds,),
            daemon=True,
            name="SyncSchedulerThread"
        )
        self._thread.start()
        logger.info(f"SyncScheduler background thread started with interval of {interval_seconds} seconds.")

    def stop(self):
        """
        Stops the optional background execution thread.
        """
        if not self._thread or not self._thread.is_alive():
            logger.warning("SyncScheduler is not running.")
            return

        self._stop_event.set()
        self._thread.join(timeout=5.0)
        logger.info("SyncScheduler background thread stopped.")

    def _scheduler_loop(self, interval_seconds: float):
        while not self._stop_event.is_set():
            try:
                sync_date = self.target_date or datetime.now(timezone.utc).date()
                logger.info(f"SyncScheduler: Triggering scheduled hourly sync for date {sync_date}...")
                self.sync_engine.apply_incremental_update(sync_date, self.conflict_strategy)
            except Exception as e:
                logger.error(f"SyncScheduler background tick failed: {str(e)}")

            # Sleep in small increments to respond quickly to stop event
            elapsed = 0.0
            chunk = 1.0
            while elapsed < interval_seconds and not self._stop_event.is_set():
                time.sleep(chunk)
                elapsed += chunk

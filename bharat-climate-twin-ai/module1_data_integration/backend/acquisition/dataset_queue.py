import time
from typing import Dict, Any, List, Optional
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("dataset_queue")

class DatasetQueueManager:
    """
    Import Queue Manager (Phase 1.2).
    Tracks async import queue items with statuses: Queued, Importing, Completed, Failed, Cancelled.
    """
    def __init__(self):
        self._queue: List[Dict[str, Any]] = [
            {
                "file_name": "rainfall_2024.nc",
                "source": "IMD Rainfall",
                "status": "Completed",
                "progress_pct": 100,
                "file_size": "2.4 GB",
                "queued_at": "Today, 09:00 AM"
            },
            {
                "file_name": "max_temp_2024.grd",
                "source": "IMD Max Temperature",
                "status": "Completed",
                "progress_pct": 100,
                "file_size": "980 MB",
                "queued_at": "Today, 09:15 AM"
            },
            {
                "file_name": "min_temp_2024.grd",
                "source": "IMD Min Temperature",
                "status": "Completed",
                "progress_pct": 100,
                "file_size": "950 MB",
                "queued_at": "Today, 09:30 AM"
            },
            {
                "file_name": "insat_lst_2024.nc",
                "source": "INSAT LST",
                "status": "Waiting",
                "progress_pct": 0,
                "file_size": "1.8 GB",
                "queued_at": "Today, 10:00 AM"
            }
        ]

    def get_queue(self) -> List[Dict[str, Any]]:
        return self._queue

    def add_to_queue(self, file_name: str, source: str, file_size: str) -> Dict[str, Any]:
        item = {
            "file_name": file_name,
            "source": source,
            "status": "Queued",
            "progress_pct": 0,
            "file_size": file_size,
            "queued_at": "Just Now"
        }
        self._queue.append(item)
        logger.info(f"Enqueued dataset import task: [{file_name}] ({source})")
        return item

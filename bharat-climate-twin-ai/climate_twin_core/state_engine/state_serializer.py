import json
import math
from datetime import datetime
from typing import Dict, Any, List, Union
from climate_twin_core.state_engine.state_snapshot import StateSnapshot

class StateSerializer:
    """
    Serializes and deserializes StateSnapshot instances.
    Handles ISO 8601 UTC timestamps, float precision, and NaN/null safety.
    """
    @staticmethod
    def serialize_snapshot(snapshot: StateSnapshot) -> Dict[str, Any]:
        """
        Converts a StateSnapshot instance to a JSON-compatible dictionary.
        """
        # Ensure timestamp is formatted as ISO 8601 with Z (UTC)
        ts_iso = snapshot.timestamp.isoformat()
        if not ts_iso.endswith("Z") and "+" not in ts_iso:
            ts_iso += "Z"
            
        lu_iso = snapshot.last_updated.isoformat()
        if not lu_iso.endswith("Z") and "+" not in lu_iso:
            lu_iso += "Z"
            
        # Clean numeric fields to handle NaN/Inf or None values
        def clean_val(v):
            if v is None:
                return None
            try:
                val = float(v)
                if math.isnan(val) or math.isinf(val):
                    return None
                return round(val, 4)
            except (ValueError, TypeError):
                return None

        return {
            "grid_id": snapshot.grid_id,
            "timestamp": ts_iso,
            "rainfall": clean_val(snapshot.rainfall),
            "max_temperature": clean_val(snapshot.max_temperature),
            "min_temperature": clean_val(snapshot.min_temperature),
            "risk_score": clean_val(snapshot.risk_score),
            "status": snapshot.status,
            "last_updated": lu_iso,
            "version": int(snapshot.version)
        }

    @staticmethod
    def deserialize_snapshot(data: Dict[str, Any]) -> StateSnapshot:
        """
        Creates a StateSnapshot instance from a dictionary.
        """
        def parse_date(date_str: str) -> datetime:
            # Handle standard ISO formats, stripping Z to parse with fromisoformat
            if date_str.endswith("Z"):
                date_str = date_str[:-1]
            # Replace character T if it exists
            return datetime.fromisoformat(date_str)

        return StateSnapshot(
            grid_id=data["grid_id"],
            timestamp=parse_date(data["timestamp"]),
            rainfall=data["rainfall"],
            max_temperature=data["max_temperature"],
            min_temperature=data["min_temperature"],
            risk_score=data["risk_score"],
            status=data.get("status"),
            last_updated=parse_date(data["last_updated"]) if "last_updated" in data else None,
            version=data.get("version", 1)
        )

    @classmethod
    def serialize_batch(cls, snapshots: List[StateSnapshot]) -> List[Dict[str, Any]]:
        """
        Converts a list of StateSnapshots to a list of dictionaries.
        """
        return [cls.serialize_snapshot(snap) for snap in snapshots]

    @classmethod
    def deserialize_batch(cls, batch_data: List[Dict[str, Any]]) -> List[StateSnapshot]:
        """
        Converts a list of dictionaries back to StateSnapshot objects.
        """
        return [cls.deserialize_snapshot(data) for data in batch_data]

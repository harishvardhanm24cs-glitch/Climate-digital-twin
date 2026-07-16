import os
import json
import uuid
import logging
import datetime
from typing import Dict, Any, List, Optional

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager

logger = logging.getLogger("climate_database")

class ClimateEvent:
    """
    Represents an active or resolved climate anomaly event (Heavy Rainfall, Heatwave, Drought, Flood Risk).
    """
    def __init__(
        self,
        event_id: str,
        grid_id: str,
        event_type: str,
        date_val: datetime.date,
        severity: str,
        confidence: float,
        description: str,
        metrics: Dict[str, Any],
        status: str = "ACTIVE"
    ):
        self.event_id = event_id
        self.grid_id = grid_id
        self.event_type = event_type
        self.date_val = date_val
        self.severity = severity
        self.confidence = round(confidence, 4)
        self.description = description
        self.metrics = metrics
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        """
        Serializes the ClimateEvent object to a JSON-compatible dictionary.
        """
        return {
            "event_id": self.event_id,
            "grid_id": self.grid_id,
            "event_type": self.event_type,
            "date": self.date_val.isoformat(),
            "severity": self.severity,
            "confidence": self.confidence,
            "description": self.description,
            "metrics": self.metrics,
            "status": self.status
        }


class ClimateEventEngine:
    """
    Scans Digital Twin active state snapshots to detect climate anomalies.
    Computes alert severities, confidence metrics, and writes JSON event logs.
    """
    def __init__(self, state_manager: StateManager, history_dir: str = "state_history/events"):
        self.state_manager = state_manager
        self.history_dir = os.path.abspath(history_dir)
        os.makedirs(self.history_dir, exist_ok=True)

    def detect_events(self, date_val: datetime.date) -> List[ClimateEvent]:
        """
        Scans active snapshots for a date and evaluates rule-based conditions to detect anomalies.
        Returns a list of detected ClimateEvent objects.
        """
        snapshots = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]
        
        events = []
        
        for snap in snapshots:
            grid_id = snap.grid_id
            rainfall = snap.rainfall
            max_temp = snap.max_temperature
            risk = snap.risk_score

            # 1. Heavy Rainfall Detection
            if rainfall is not None and rainfall >= 100.0:
                severity = "CRITICAL" if rainfall >= 150.0 else "WARNING"
                # Confidence scales between 0.75 and 1.0 based on rainfall intensity
                confidence = min(1.0, 0.75 + (rainfall - 100.0) / 200.0)
                desc = f"Heavy rainfall of {round(rainfall, 2)} mm detected."
                
                events.append(ClimateEvent(
                    event_id=str(uuid.uuid4()),
                    grid_id=grid_id,
                    event_type="heavy_rainfall",
                    date_val=date_val,
                    severity=severity,
                    confidence=confidence,
                    description=desc,
                    metrics={"rainfall": rainfall, "risk_score": risk}
                ))

            # 2. Heatwave Detection
            if max_temp is not None and max_temp >= 40.0:
                severity = "CRITICAL" if max_temp >= 45.0 else "WARNING"
                # Confidence scales between 0.8 and 1.0 based on max temp margin
                confidence = min(1.0, 0.8 + (max_temp - 40.0) / 25.0)
                desc = f"Heatwave detected with peak temperature of {round(max_temp, 2)} C."
                
                events.append(ClimateEvent(
                    event_id=str(uuid.uuid4()),
                    grid_id=grid_id,
                    event_type="heatwave",
                    date_val=date_val,
                    severity=severity,
                    confidence=confidence,
                    description=desc,
                    metrics={"max_temperature": max_temp, "risk_score": risk}
                ))

            # 3. Drought Detection
            # Trigger: low rainfall (< 5.0mm) combined with high risk score (>= 2.0)
            if rainfall is not None and rainfall < 5.0 and risk >= 2.0:
                severity = "CRITICAL" if rainfall < 1.0 and risk >= 4.0 else "WARNING"
                # Confidence scales between 0.65 and 1.0 based on risk score correlation
                confidence = min(1.0, 0.65 + 0.06 * risk)
                desc = f"Drought conditions detected with high risk score ({round(risk, 2)}) and low rainfall ({round(rainfall, 2)} mm)."
                
                events.append(ClimateEvent(
                    event_id=str(uuid.uuid4()),
                    grid_id=grid_id,
                    event_type="drought",
                    date_val=date_val,
                    severity=severity,
                    confidence=confidence,
                    description=desc,
                    metrics={"rainfall": rainfall, "risk_score": risk}
                ))

            # 4. Flood Risk Detection
            # Trigger: extreme rainfall (>= 120.0mm) or heavy rainfall with high risk score
            if rainfall is not None and (rainfall >= 120.0 or (rainfall >= 100.0 and risk >= 3.0)):
                severity = "CRITICAL" if rainfall >= 150.0 or (rainfall >= 100.0 and risk >= 4.0) else "WARNING"
                # Confidence scales between 0.7 and 1.0 based on risk score correlation
                confidence = min(1.0, 0.7 + 0.05 * risk)
                desc = f"Elevated flood risk detected due to heavy rainfall ({round(rainfall, 2)} mm) and risk score ({round(risk, 2)})."
                
                events.append(ClimateEvent(
                    event_id=str(uuid.uuid4()),
                    grid_id=grid_id,
                    event_type="flood_risk",
                    date_val=date_val,
                    severity=severity,
                    confidence=confidence,
                    description=desc,
                    metrics={"rainfall": rainfall, "risk_score": risk}
                ))

        return events

    def store_event_history(self, date_val: datetime.date, events: List[ClimateEvent]) -> str:
        """
        Saves the detected events list to a JSON file.
        """
        date_str = date_val.isoformat()
        file_name = f"events_{date_str}.json"
        file_path = os.path.join(self.history_dir, file_name)
        
        payload = {
            "date": date_str,
            "detection_time": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
            "total_events": len(events),
            "events": [e.to_dict() for e in events]
        }
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4)
            logger.info(f"Event history saved to: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to write event history file {file_path}: {str(e)}")
            raise

    def get_event_history(self) -> List[Dict[str, Any]]:
        """
        Scans history directory and compiles all past climate anomaly events.
        """
        pattern = os.path.join(self.history_dir, "events_*.json")
        import glob
        log_files = glob.glob(pattern)
        
        all_events = []
        for file_path in log_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for e in data.get("events", []):
                    all_events.append(e)
            except Exception as e:
                logger.warning(f"Failed to parse event log file {file_path}: {str(e)}")

        # Sort by date descending
        all_events.sort(key=lambda x: x.get("date", ""), reverse=True)
        return all_events

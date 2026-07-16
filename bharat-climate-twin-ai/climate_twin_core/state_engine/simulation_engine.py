import os
import json
import uuid
import logging
import datetime
from typing import Dict, Any, List, Optional, Tuple

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_manager import StateManager

logger = logging.getLogger("climate_database")

class ScenarioSimulationEngine:
    """
    Executes rule-based 'What-If' climate scenario simulations on grid states.
    Supports temperature offsets, rainfall scaling, heatwaves, and droughts.
    Dynamically recalculates risk scores, warnings, and transitions.
    """
    def __init__(
        self,
        state_manager: StateManager,
        history_dir: str = "state_history/simulations",
        result_path: str = "simulation_result.json"
    ):
        self.state_manager = state_manager
        self.history_dir = os.path.abspath(history_dir)
        self.result_path = os.path.abspath(result_path)
        os.makedirs(self.history_dir, exist_ok=True)
        
        self.valid_scenarios = {
            "temperature_increase",
            "rainfall_increase",
            "rainfall_decrease",
            "heatwave",
            "drought"
        }

    def run_simulation(
        self,
        date_val: datetime.date,
        scenario_type: str,
        parameter_value: float,
        name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes a "What-If" climate scenario simulation on snapshots for a date.
        Stores output to simulation_result.json and simulation history logs.
        """
        if scenario_type not in self.valid_scenarios:
            raise ValueError(
                f"Invalid scenario_type: '{scenario_type}'. "
                f"Must be one of: {list(self.valid_scenarios)}"
            )

        # Get snapshots for date_val from state manager
        snapshots = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]
        
        if not snapshots:
            raise ValueError(f"No active snapshots found in StateManager for date {date_val}")

        simulation_id = str(uuid.uuid4())
        exec_time = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        sim_name = name or f"Simulation_{scenario_type}_{parameter_value}_{simulation_id[:8]}"

        simulated_snapshots = []
        
        # Track transitions
        transitions = {
            "normal_to_warning": 0,
            "normal_to_critical": 0,
            "warning_to_critical": 0,
            "no_change": 0,
            "status_decreased": 0
        }

        for snap in snapshots:
            # Copy parameters to run sandbox simulation without mutating state manager active states
            rainfall = snap.rainfall
            max_temp = snap.max_temperature
            min_temp = snap.min_temperature
            risk_score = snap.risk_score
            
            # Apply rule-based scenario changes
            if scenario_type == "temperature_increase":
                max_temp += parameter_value
                if min_temp is not None:
                    min_temp += parameter_value
                # +0.2 risk score per 1 degree C rise
                risk_score += 0.2 * parameter_value
                
            elif scenario_type == "rainfall_increase":
                if rainfall is not None:
                    rainfall *= (1.0 + parameter_value / 100.0)
                    if rainfall >= 150.0:
                        risk_score += 1.5
                        
            elif scenario_type == "rainfall_decrease":
                if rainfall is not None:
                    rainfall *= (1.0 - parameter_value / 100.0)
                    rainfall = max(0.0, rainfall)
                    # Low rainfall/dry conditions increase drought risk
                    if rainfall < 5.0:
                        risk_score += 1.0
                        
            elif scenario_type == "heatwave":
                # Heatwave delta temperature rise (default offset or parameter_value)
                offset = parameter_value if parameter_value != 0 else 5.0
                max_temp += offset
                if min_temp is not None:
                    min_temp += (offset * 0.6)  # Night temp also rises
                risk_score += 1.5
                
            elif scenario_type == "drought":
                # Drought kills all rainfall
                rainfall = 0.0
                # Heavy risk score penalty
                risk_score += 2.0

            # Clamp risk score
            risk_score = max(0.0, min(5.0, risk_score))

            # Recalculate status dynamically
            sim_status = "NORMAL"
            if risk_score >= 4.0 or max_temp >= 45.0:
                sim_status = "CRITICAL"
            elif risk_score >= 2.0 or max_temp >= 40.0 or (rainfall is not None and rainfall >= 150.0):
                sim_status = "WARNING"

            # Classify transition
            before_status = snap.status
            if before_status == sim_status:
                transitions["no_change"] += 1
            elif before_status == "NORMAL" and sim_status == "WARNING":
                transitions["normal_to_warning"] += 1
            elif before_status == "NORMAL" and sim_status == "CRITICAL":
                transitions["normal_to_critical"] += 1
            elif before_status == "WARNING" and sim_status == "CRITICAL":
                transitions["warning_to_critical"] += 1
            else:
                transitions["status_decreased"] += 1

            sim_snap = StateSnapshot(
                grid_id=snap.grid_id,
                timestamp=snap.timestamp,
                rainfall=rainfall,
                max_temperature=max_temp,
                min_temperature=min_temp,
                risk_score=risk_score,
                status=sim_status,
                last_updated=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None),
                version=snap.version
            )
            simulated_snapshots.append(sim_snap)

        # Compute summary averages
        avg_temp_before = sum(s.max_temperature for s in snapshots) / len(snapshots)
        avg_temp_after = sum(s.max_temperature for s in simulated_snapshots) / len(simulated_snapshots)
        
        avg_rain_before = sum(s.rainfall for s in snapshots if s.rainfall is not None) / len(snapshots)
        avg_rain_after = sum(s.rainfall for s in simulated_snapshots if s.rainfall is not None) / len(simulated_snapshots)

        avg_risk_before = sum(s.risk_score for s in snapshots) / len(snapshots)
        avg_risk_after = sum(s.risk_score for s in simulated_snapshots) / len(simulated_snapshots)

        payload = {
            "simulation_id": simulation_id,
            "name": sim_name,
            "timestamp": exec_time,
            "date": date_val.isoformat(),
            "scenario_type": scenario_type,
            "parameter_value": parameter_value,
            "summary": {
                "average_max_temperature_before": round(avg_temp_before, 4),
                "average_max_temperature_after": round(avg_temp_after, 4),
                "average_rainfall_before": round(avg_rain_before, 4),
                "average_rainfall_after": round(avg_rain_after, 4),
                "average_risk_score_before": round(avg_risk_before, 4),
                "average_risk_score_after": round(avg_risk_after, 4),
                "transitions": transitions
            },
            "grids": StateSerializer.serialize_batch(simulated_snapshots)
        }

        # 1. Store to simulation history log
        log_file = os.path.join(self.history_dir, f"simulation_{date_val.isoformat()}_{simulation_id}.json")
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4)
            logger.info(f"Simulation history logged to: {log_file}")
        except Exception as e:
            logger.error(f"Failed to write simulation history log {log_file}: {str(e)}")

        # 2. Overwrite simulation_result.json at project root/path
        try:
            with open(self.result_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4)
            logger.info(f"Latest simulation result exported to: {self.result_path}")
        except Exception as e:
            logger.error(f"Failed to write latest simulation result {self.result_path}: {str(e)}")

        return payload

    def get_simulation_history(self) -> List[Dict[str, Any]]:
        """
        Scans history directory and returns a list of all runs with parameters and summaries.
        Sorted by execution timestamp descending.
        """
        pattern = os.path.join(self.history_dir, "simulation_*.json")
        import glob
        log_files = glob.glob(pattern)
        
        runs = []
        for file_path in log_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                runs.append({
                    "simulation_id": data.get("simulation_id"),
                    "name": data.get("name"),
                    "timestamp": data.get("timestamp"),
                    "date": data.get("date"),
                    "scenario_type": data.get("scenario_type"),
                    "parameter_value": data.get("parameter_value"),
                    "summary": data.get("summary")
                })
            except Exception as e:
                logger.warning(f"Failed to parse simulation log {file_path}: {str(e)}")

        runs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return runs

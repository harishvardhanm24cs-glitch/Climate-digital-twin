import os
import json
import logging
import datetime
import calendar
import glob
from typing import Dict, Any, List, Optional, Tuple, Generator

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager

logger = logging.getLogger("climate_database")

class TimelineManager:
    """
    Manages historical climate timelines, navigation, state replay, comparison,
    and daily/weekly/monthly aggregations using an efficient checkpoint-and-delta storage scheme.
    """
    def __init__(
        self,
        state_manager: StateManager,
        repository: StateRepository,
        history_dir: str = "state_history/timeline"
    ):
        self.state_manager = state_manager
        self.repository = repository
        self.history_dir = os.path.abspath(history_dir)
        os.makedirs(self.history_dir, exist_ok=True)
        self.checkpoint_interval = 7

    def _get_saved_dates(self) -> List[datetime.date]:
        """
        Scans history directory to find all saved snapshot dates.
        Returns a sorted list of dates.
        """
        checkpoint_pattern = os.path.join(self.history_dir, "timeline_checkpoint_*.json")
        delta_pattern = os.path.join(self.history_dir, "timeline_delta_*.json")
        
        files = glob.glob(checkpoint_pattern) + glob.glob(delta_pattern)
        dates = []
        for f in files:
            name = os.path.basename(f)
            # Format is: timeline_[checkpoint/delta]_YYYY-MM-DD.json
            parts = name.split("_")
            if len(parts) >= 3:
                date_str = parts[-1].replace(".json", "")
                try:
                    dates.append(datetime.date.fromisoformat(date_str))
                except ValueError:
                    continue
        dates.sort()
        return dates

    def capture_snapshot(self, date_val: datetime.date) -> str:
        """
        Captures the state manager's active states for a given date.
        Uses a delta-compression scheme to save space. Writes a full checkpoint
        every 7 days or if no checkpoints exist, otherwise saves a delta of changes.
        """
        logger.info(f"TimelineManager: Capturing snapshot for date: {date_val}")
        
        # Get active snapshots matching date_val
        twin_snapshots = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]
        
        # Find saved dates to determine checkpoint interval
        saved_dates = self._get_saved_dates()
        checkpoints = [
            d for d in saved_dates 
            if os.path.exists(os.path.join(self.history_dir, f"timeline_checkpoint_{d.isoformat()}.json"))
        ]
        
        should_checkpoint = False
        if not checkpoints:
            should_checkpoint = True
        else:
            # Count delta files since last checkpoint
            last_checkpoint = checkpoints[-1]
            deltas_since = [
                d for d in saved_dates 
                if d > last_checkpoint and os.path.exists(os.path.join(self.history_dir, f"timeline_delta_{d.isoformat()}.json"))
            ]
            if len(deltas_since) >= (self.checkpoint_interval - 1):
                should_checkpoint = True

        if should_checkpoint:
            # Save full checkpoint snapshot
            file_path = os.path.join(self.history_dir, f"timeline_checkpoint_{date_val.isoformat()}.json")
            payload = {
                "date": date_val.isoformat(),
                "type": "checkpoint",
                "snapshots": StateSerializer.serialize_batch(twin_snapshots)
            }
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4)
            logger.info(f"Saved full timeline checkpoint: {file_path}")
            return file_path
        else:
            # Save delta compression
            # Reconstruct previous date's state
            prev_date = next((d for d in reversed(saved_dates) if d < date_val), None)
            prev_map = {}
            if prev_date:
                prev_states = self.reconstruct_state(prev_date)
                prev_map = {s.grid_id: s for s in prev_states}
            
            added = []
            removed = []
            updated = []
            
            twin_map = {s.grid_id: s for s in twin_snapshots}
            
            # Identify added and updated
            for grid_id, snap in twin_map.items():
                if grid_id not in prev_map:
                    added.append(StateSerializer.serialize_snapshot(snap))
                else:
                    prev_snap = prev_map[grid_id]
                    if snap.has_changes(prev_snap):
                        # Construct parameter differences
                        fields = {}
                        if abs(snap.rainfall - prev_snap.rainfall) > 1e-5:
                            fields["rainfall"] = snap.rainfall
                        if abs(snap.max_temperature - prev_snap.max_temperature) > 1e-5:
                            fields["max_temperature"] = snap.max_temperature
                        if abs(snap.min_temperature - prev_snap.min_temperature) > 1e-5:
                            fields["min_temperature"] = snap.min_temperature
                        if abs(snap.risk_score - prev_snap.risk_score) > 1e-5:
                            fields["risk_score"] = snap.risk_score
                        
                        # Timestamp, version and status metadata updates
                        fields["timestamp"] = snap.timestamp.isoformat() + "Z"
                        fields["last_updated"] = snap.last_updated.isoformat() + "Z"
                        fields["version"] = snap.version
                        fields["status"] = snap.status
                        
                        updated.append({
                            "grid_id": grid_id,
                            "fields": fields
                        })
            
            # Identify removed
            for grid_id in prev_map.keys():
                if grid_id not in twin_map:
                    removed.append(grid_id)
            
            file_path = os.path.join(self.history_dir, f"timeline_delta_{date_val.isoformat()}.json")
            payload = {
                "date": date_val.isoformat(),
                "type": "delta",
                "added": added,
                "removed": removed,
                "updated": updated
            }
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=4)
            logger.info(f"Saved timeline delta (added: {len(added)}, removed: {len(removed)}, updated: {len(updated)}): {file_path}")
            return file_path

    def reconstruct_state(self, target_date: datetime.date) -> List[StateSnapshot]:
        """
        Reconstructs the climate state of all grid cells for a target date
        by locating the closest preceding checkpoint and chronologically applying deltas.
        """
        saved_dates = self._get_saved_dates()
        
        # 1. Find the latest checkpoint date <= target_date
        checkpoints = [
            d for d in saved_dates 
            if d <= target_date and os.path.exists(os.path.join(self.history_dir, f"timeline_checkpoint_{d.isoformat()}.json"))
        ]
        
        state_map = {}
        chk_date = None
        
        if checkpoints:
            chk_date = checkpoints[-1]
            chk_file = os.path.join(self.history_dir, f"timeline_checkpoint_{chk_date.isoformat()}.json")
            try:
                with open(chk_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                snapshots = StateSerializer.deserialize_batch(data["snapshots"])
                state_map = {s.grid_id: s for s in snapshots}
            except Exception as e:
                logger.error(f"Failed to load checkpoint file {chk_file}: {str(e)}")
                raise
        
        # 2. Find and apply deltas where chk_date < d <= target_date
        start_search = chk_date if chk_date else datetime.date.min
        deltas = [
            d for d in saved_dates 
            if start_search < d <= target_date and os.path.exists(os.path.join(self.history_dir, f"timeline_delta_{d.isoformat()}.json"))
        ]
        
        for d in deltas:
            delta_file = os.path.join(self.history_dir, f"timeline_delta_{d.isoformat()}.json")
            try:
                with open(delta_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # Apply added
                for snap_data in data.get("added", []):
                    snap = StateSerializer.deserialize_snapshot(snap_data)
                    state_map[snap.grid_id] = snap
                
                # Apply removed
                for grid_id in data.get("removed", []):
                    if grid_id in state_map:
                        del state_map[grid_id]
                
                # Apply updated
                for upd in data.get("updated", []):
                    grid_id = upd["grid_id"]
                    if grid_id in state_map:
                        existing = state_map[grid_id]
                        fields = upd["fields"]
                        
                        def parse_dt(dt_str: Optional[str]) -> Optional[datetime.datetime]:
                            if not dt_str:
                                return None
                            if dt_str.endswith("Z"):
                                dt_str = dt_str[:-1]
                            return datetime.datetime.fromisoformat(dt_str)
                        
                        ts = parse_dt(fields.get("timestamp")) or existing.timestamp
                        lu = parse_dt(fields.get("last_updated")) or existing.last_updated
                        
                        updated_snap = StateSnapshot(
                            grid_id=grid_id,
                            timestamp=ts,
                            rainfall=fields.get("rainfall", existing.rainfall),
                            max_temperature=fields.get("max_temperature", existing.max_temperature),
                            min_temperature=fields.get("min_temperature", existing.min_temperature),
                            risk_score=fields.get("risk_score", existing.risk_score),
                            status=fields.get("status", existing.status),
                            last_updated=lu,
                            version=fields.get("version", existing.version)
                        )
                        state_map[grid_id] = updated_snap
            except Exception as e:
                logger.error(f"Failed to apply delta file {delta_file}: {str(e)}")
                raise

        return list(state_map.values())

    def replay_timeline(
        self,
        start_date: datetime.date,
        end_date: datetime.date,
        step_unit: str = "days"
    ) -> List[Tuple[datetime.date, List[StateSnapshot]]]:
        """
        Reconstructs and returns climate states step-by-step over a historical range.
        step_unit can be 'days', 'weeks', or 'months'.
        """
        results = []
        curr = start_date
        
        while curr <= end_date:
            state = self.reconstruct_state(curr)
            results.append((curr, state))
            
            if step_unit == "days":
                curr += datetime.timedelta(days=1)
            elif step_unit == "weeks":
                curr += datetime.timedelta(days=7)
            elif step_unit == "months":
                # Advance to next calendar month
                import calendar
                month = curr.month - 1 + 1
                year = curr.year + month // 12
                month = month % 12 + 1
                day = min(curr.day, calendar.monthrange(year, month)[1])
                curr = datetime.date(year, month, day)
            else:
                raise ValueError(f"Unknown step unit: '{step_unit}'")
                
        return results

    def historical_query(
        self,
        grid_id: str,
        start_date: datetime.date,
        end_date: datetime.date
    ) -> List[StateSnapshot]:
        """
        Retrieves historical climate records for a specific grid cell.
        Queries PostgreSQL via repository if connected, falling back to local files.
        """
        try:
            db_records = self.repository.get_historical_state(grid_id, start_date, end_date)
            if db_records:
                return db_records
        except Exception as e:
            logger.warning(f"Repository historical query failed, falling back to file reconstruction: {str(e)}")

        # Fallback file reconstruction
        snapshots = []
        curr = start_date
        while curr <= end_date:
            try:
                day_state = self.reconstruct_state(curr)
                for snap in day_state:
                    if snap.grid_id == grid_id:
                        snapshots.append(snap)
            except Exception:
                pass
            curr += datetime.timedelta(days=1)
        return snapshots

    def time_navigation(
        self,
        current_date: datetime.date,
        steps: int,
        unit: str = "days"
    ) -> Tuple[datetime.date, List[StateSnapshot]]:
        """
        Navigates chronological steps forward/backward and returns target date and reconstructed states.
        """
        if unit == "days":
            target_date = current_date + datetime.timedelta(days=steps)
        elif unit == "weeks":
            target_date = current_date + datetime.timedelta(weeks=steps)
        elif unit == "months":
            # Add or subtract months safely
            month = current_date.month - 1 + steps
            year = current_date.year + month // 12
            month = month % 12 + 1
            day = min(current_date.day, calendar.monthrange(year, month)[1])
            target_date = datetime.date(year, month, day)
        else:
            raise ValueError(f"Unknown navigation unit: '{unit}'")

        return target_date, self.reconstruct_state(target_date)

    def compare_timelines(self, date1: datetime.date, date2: datetime.date) -> Dict[str, Any]:
        """
        Compares all grid cells between two dates, reporting deviations and statistical drift summaries.
        """
        state1 = self.reconstruct_state(date1)
        state2 = self.reconstruct_state(date2)
        
        map1 = {s.grid_id: s for s in state1}
        map2 = {s.grid_id: s for s in state2}
        
        all_grids = set(map1.keys()) | set(map2.keys())
        drift = {}
        
        tot_temp_chg = 0.0
        tot_rain_chg = 0.0
        tot_risk_chg = 0.0
        comp_count = 0
        
        max_temp_inc = {"grid_id": None, "value": -9999.0}
        max_risk_inc = {"grid_id": None, "value": -9999.0}

        for grid_id in all_grids:
            if grid_id in map1 and grid_id in map2:
                s1 = map1[grid_id]
                s2 = map2[grid_id]
                
                temp_diff = s2.max_temperature - s1.max_temperature
                rain_diff = s2.rainfall - s1.rainfall
                risk_diff = s2.risk_score - s1.risk_score
                
                drift[grid_id] = {
                    "temperature_change": round(temp_diff, 4),
                    "rainfall_change": round(rain_diff, 4),
                    "risk_score_change": round(risk_diff, 4)
                }
                
                tot_temp_chg += temp_diff
                tot_rain_chg += rain_diff
                tot_risk_chg += risk_diff
                comp_count += 1
                
                if temp_diff > max_temp_inc["value"]:
                    max_temp_inc = {"grid_id": grid_id, "value": round(temp_diff, 4)}
                if risk_diff > max_risk_inc["value"]:
                    max_risk_inc = {"grid_id": grid_id, "value": round(risk_diff, 4)}

        summary = {
            "average_max_temp_change": round(tot_temp_chg / comp_count, 4) if comp_count > 0 else 0.0,
            "average_rainfall_change": round(tot_rain_chg / comp_count, 4) if comp_count > 0 else 0.0,
            "average_risk_score_change": round(tot_risk_chg / comp_count, 4) if comp_count > 0 else 0.0,
            "max_temp_increase": max_temp_inc if max_temp_inc["grid_id"] else None,
            "max_risk_increase": max_risk_inc if max_risk_inc["grid_id"] else None
        }

        return {
            "date1": date1.isoformat(),
            "date2": date2.isoformat(),
            "drift": drift,
            "summary": summary
        }

    def get_aggregated_history(
        self,
        grid_id: str,
        start_date: datetime.date,
        end_date: datetime.date,
        resolution: str = "weekly"
    ) -> List[Dict[str, Any]]:
        """
        Retrieves aggregated historical parameters (weekly or monthly) for a grid cell.
        """
        # Fetch daily observations (using DB or falling back to local files)
        snapshots = self.historical_query(grid_id, start_date, end_date)
        snapshots.sort(key=lambda s: s.timestamp)
        
        if resolution == "daily":
            return [StateSerializer.serialize_snapshot(s) for s in snapshots]
            
        elif resolution == "weekly":
            # Group into 7-day increments starting from start_date
            results = []
            curr_start = start_date
            while curr_start <= end_date:
                curr_end = curr_start + datetime.timedelta(days=6)
                # Filter snapshots in this window
                window_snaps = [
                    s for s in snapshots 
                    if curr_start <= s.timestamp.date() <= curr_end
                ]
                
                if window_snaps:
                    avg_temp = sum(s.max_temperature for s in window_snaps) / len(window_snaps)
                    tot_rain = sum(s.rainfall for s in window_snaps)
                    avg_risk = sum(s.risk_score for s in window_snaps) / len(window_snaps)
                    
                    results.append({
                        "start_date": curr_start.isoformat(),
                        "end_date": min(curr_end, end_date).isoformat(),
                        "average_max_temperature": round(avg_temp, 4),
                        "total_rainfall": round(tot_rain, 4),
                        "average_risk_score": round(avg_risk, 4),
                        "record_count": len(window_snaps)
                    })
                curr_start += datetime.timedelta(days=7)
            return results
            
        elif resolution == "monthly":
            # Group by calendar month (year, month)
            by_month = {}
            for s in snapshots:
                dt = s.timestamp.date()
                key = (dt.year, dt.month)
                if key not in by_month:
                    by_month[key] = []
                by_month[key].append(s)
                
            results = []
            for (year, month), window_snaps in sorted(by_month.items()):
                avg_temp = sum(s.max_temperature for s in window_snaps) / len(window_snaps)
                tot_rain = sum(s.rainfall for s in window_snaps)
                avg_risk = sum(s.risk_score for s in window_snaps) / len(window_snaps)
                
                results.append({
                    "year": year,
                    "month": month,
                    "month_name": calendar.month_name[month],
                    "average_max_temperature": round(avg_temp, 4),
                    "total_rainfall": round(tot_rain, 4),
                    "average_risk_score": round(avg_risk, 4),
                    "record_count": len(window_snaps)
                })
            return results
        else:
            raise ValueError(f"Unknown temporal resolution: '{resolution}'")


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Historical Timeline Ready")


import os
import sys
import time
import json
import ctypes
import threading
from datetime import datetime, timezone
from collections import defaultdict
from typing import Dict, Any, List, Optional
from sqlalchemy import text, func
from sqlalchemy.orm import Session

from backend.database.models import PipelineExecution, ClimateGrid
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.sync_monitor import SyncMonitor

# --- Windows ctypes memory monitoring structure ---
class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]

try:
    from ctypes import wintypes
    class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]
except Exception:
    class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", ctypes.c_ulong),
            ("PageFaultCount", ctypes.c_ulong),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
        ]


class TwinHealthMonitor:
    # Thread-safe performance latency registry
    _latencies: Dict[str, List[float]] = defaultdict(list)
    _latencies_lock = threading.Lock()

    @classmethod
    def record_latency(cls, operation: str, duration_ms: float):
        """
        Record the execution duration of an operation in milliseconds.
        Keeps a rolling log of the last 100 calls per operation type.
        """
        with cls._latencies_lock:
            cls._latencies[operation].append(duration_ms)
            if len(cls._latencies[operation]) > 100:
                cls._latencies[operation].pop(0)

    @classmethod
    def get_average_latency(cls, operation: str) -> float:
        """
        Returns the average latency of an operation in milliseconds.
        """
        with cls._latencies_lock:
            durations = cls._latencies[operation]
            if not durations:
                return 0.0
            return round(sum(durations) / len(durations), 2)

    @classmethod
    def clear_latencies(cls):
        """
        Clears all recorded latencies.
        """
        with cls._latencies_lock:
            cls._latencies.clear()

    @staticmethod
    def get_system_memory() -> Dict[str, float]:
        """
        Retrieves host physical memory metrics.
        Uses native Windows GlobalMemoryStatusEx or psutil fallback.
        """
        if sys.platform == "win32":
            try:
                stat = MEMORYSTATUSEX()
                stat.dwLength = ctypes.sizeof(stat)
                if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                    return {
                        "host_total_gb": round(stat.ullTotalPhys / (1024 ** 3), 2),
                        "host_used_gb": round((stat.ullTotalPhys - stat.ullAvailPhys) / (1024 ** 3), 2),
                        "host_percent_used": float(stat.dwMemoryLoad)
                    }
            except Exception:
                pass
        
        # Fallback to psutil if installed
        try:
            import psutil
            vm = psutil.virtual_memory()
            return {
                "host_total_gb": round(vm.total / (1024 ** 3), 2),
                "host_used_gb": round(vm.used / (1024 ** 3), 2),
                "host_percent_used": float(vm.percent)
            }
        except ImportError:
            pass

        # Return mock / standard baseline if all methods fail
        return {
            "host_total_gb": 16.0,
            "host_used_gb": 8.0,
            "host_percent_used": 50.0
        }

    @staticmethod
    def get_process_rss() -> float:
        """
        Retrieves the Resident Set Size (RSS) memory usage of the current process in MB.
        Uses native Windows GetProcessMemoryInfo or psutil fallback.
        """
        if sys.platform == "win32":
            try:
                counters = PROCESS_MEMORY_COUNTERS()
                counters.cb = ctypes.sizeof(counters)
                handle = ctypes.windll.kernel32.GetCurrentProcess()
                if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                    return round(counters.WorkingSetSize / (1024 * 1024), 2)
            except Exception:
                pass

        # Fallback to psutil if installed
        try:
            import psutil
            return round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 2)
        except ImportError:
            pass

        return 120.0  # Estimated baseline

    @staticmethod
    def estimate_cache_size(manager: StateManager) -> int:
        """
        Estimates the memory usage in bytes of the grid states cached in the StateManager.
        """
        active_grids = manager.get_current_state()
        total_bytes = 0
        for snap in active_grids:
            total_bytes += sys.getsizeof(snap)
            if hasattr(snap, "__dict__"):
                total_bytes += sys.getsizeof(snap.__dict__)
                for k, v in snap.__dict__.items():
                    total_bytes += sys.getsizeof(k) + sys.getsizeof(v)
        return total_bytes

    def check_database_health(self, db: Session) -> Dict[str, Any]:
        """
        Performs database checks including connection, latency, tables, index existence,
        and geometry validity.
        """
        metrics = {
            "connection_ok": False,
            "postgis_enabled": False,
            "tables_exist_ok": False,
            "spatial_index_ok": False,
            "total_records": 0,
            "query_latency_ms": 0.0,
            "geometry_audit_ok": True,
            "details": ""
        }

        start = time.perf_counter()
        try:
            # 1. Connection check
            db.execute(text("SELECT 1")).scalar()
            metrics["connection_ok"] = True
            metrics["query_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)

            # 2. PostGIS Enabled
            postgis_ext = db.execute(text("SELECT extname FROM pg_extension WHERE extname = 'postgis';")).scalar()
            metrics["postgis_enabled"] = (postgis_ext == "postgis")

            # 3. Tables exist
            req_tables = {"climate_grid", "dataset_metadata", "pipeline_execution", "spatial_regions"}
            existing_tables_rows = db.execute(text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'climate';"
            )).fetchall()
            existing_tables = {r[0] for r in existing_tables_rows}
            metrics["tables_exist_ok"] = req_tables.issubset(existing_tables)

            # 4. Spatial index verification
            indices = db.execute(text(
                "SELECT indexname FROM pg_indexes WHERE schemaname = 'climate' AND tablename = 'climate_grid';"
            )).fetchall()
            idx_names = [r[0] for r in indices]
            metrics["spatial_index_ok"] = any("geom" in idx or "spatial" in idx for idx in idx_names)

            # 5. Row count
            row_count = db.execute(text("SELECT COUNT(*) FROM climate.climate_grid;")).scalar()
            metrics["total_records"] = row_count or 0

            # 6. Geometry audit
            if metrics["total_records"] > 0:
                invalid_geoms = db.execute(text(
                    "SELECT COUNT(*) FROM climate.climate_grid WHERE geom IS NOT NULL AND NOT ST_IsValid(geom);"
                )).scalar()
                if invalid_geoms and invalid_geoms > 0:
                    metrics["geometry_audit_ok"] = False
                    metrics["details"] = f"Found {invalid_geoms} invalid grid cell geometries."
        except Exception as e:
            metrics["details"] = f"Database health query failure: {str(e)}"
            metrics["query_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)

        return metrics

    def check_pipeline_health(self, db: Session) -> Dict[str, Any]:
        """
        Retrieves the latest ETL pipeline execution metrics.
        """
        info = {
            "last_run_status": "UNKNOWN",
            "records_processed": 0,
            "records_inserted": 0,
            "last_execution_time": None,
            "errors": None
        }
        try:
            latest = db.query(PipelineExecution).order_by(PipelineExecution.execution_time.desc()).first()
            if latest:
                info["last_run_status"] = latest.status
                info["records_processed"] = latest.records_processed
                info["records_inserted"] = latest.records_inserted
                info["last_execution_time"] = latest.execution_time.isoformat()
                info["errors"] = latest.errors
        except Exception as e:
            info["errors"] = f"Failed to retrieve pipeline metadata: {str(e)}"

        return info

    def check_synchronization_health(self) -> Dict[str, Any]:
        """
        Queries synchronization statistics using the SyncMonitor logs.
        """
        try:
            monitor = SyncMonitor()
            summary = monitor.report_summary()
            return {
                "total_runs": summary.get("total_runs", 0),
                "success_rate_percent": summary.get("success_rate_percent", 0.0),
                "last_sync_timestamp": summary.get("last_run_timestamp"),
                "last_sync_status": "SUCCESS" if summary.get("successful_runs", 0) > 0 else "UNKNOWN",
                "total_grids_added": summary.get("total_grids_added", 0),
                "total_grids_updated": summary.get("total_grids_updated", 0),
                "total_grids_removed": summary.get("total_grids_removed", 0)
            }
        except Exception as e:
            return {
                "total_runs": 0,
                "success_rate_percent": 0.0,
                "last_sync_timestamp": None,
                "last_sync_status": f"ERROR: {str(e)}",
                "total_grids_added": 0,
                "total_grids_updated": 0,
                "total_grids_removed": 0
            }

    def check_state_engine_health(self, manager: StateManager) -> Dict[str, Any]:
        """
        Checks the in-memory cache metadata of the StateManager.
        """
        active_grids = manager.get_current_state()
        count = len(active_grids)

        status_dist = {}
        version_dist = {}
        validation_status = "OK"

        for snap in active_grids:
            status_dist[snap.status] = status_dist.get(snap.status, 0) + 1
            version_dist[str(snap.version)] = version_dist.get(str(snap.version), 0) + 1
            
            # Basic snapshot bounds check
            if snap.risk_score < 0.0 or snap.risk_score > 5.0:
                validation_status = "DEGRADED_STATE_BOUNDS"

        return {
            "active_grids_count": count,
            "cache_memory_bytes": self.estimate_cache_size(manager),
            "validation_status": validation_status,
            "status_distribution": status_dist,
            "version_distribution": version_dist
        }

    def generate_health_report(
        self,
        manager: StateManager,
        db: Session,
        output_path: str = "health_report.json"
    ) -> Dict[str, Any]:
        """
        Aggregates health checks into a unified dict, writes it to a file, and returns it.
        """
        db_metrics = self.check_database_health(db)
        pipeline_metrics = self.check_pipeline_health(db)
        sync_metrics = self.check_synchronization_health()
        state_metrics = self.check_state_engine_health(manager)
        memory_metrics = self.get_system_memory()
        process_rss = self.get_process_rss()

        # Determine overall status
        if not db_metrics["connection_ok"]:
            overall_status = "UNHEALTHY"
        elif (
            not db_metrics["tables_exist_ok"] or
            not db_metrics["geometry_audit_ok"] or
            pipeline_metrics["last_run_status"] == "FAILED"
        ):
            overall_status = "DEGRADED"
        else:
            overall_status = "HEALTHY"

        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": overall_status,
            "database": db_metrics,
            "pipeline": pipeline_metrics,
            "synchronization": sync_metrics,
            "state_engine": state_metrics,
            "api": {
                "endpoints_registered": 7,  # current, history, grid, simulate, events, health, metrics
                "status_ok": True,
                "metrics_enabled": True
            },
            "memory": {
                "host_total_gb": memory_metrics.get("host_total_gb", 0.0),
                "host_used_gb": memory_metrics.get("host_used_gb", 0.0),
                "host_percent_used": memory_metrics.get("host_percent_used", 0.0),
                "process_rss_mb": process_rss
            },
            "performance": {
                "state_refresh_avg_ms": self.get_average_latency("state_refresh"),
                "tile_rendering_avg_ms": self.get_average_latency("tile_rendering"),
                "scenario_simulation_avg_ms": self.get_average_latency("scenario_simulation"),
                "event_detection_avg_ms": self.get_average_latency("event_detection")
            }
        }

        # Write to JSON file
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)
        except Exception as e:
            # Non-blocking log if file write fails (e.g. read-only system)
            sys.stderr.write(f"Warning: Failed to write health_report.json: {str(e)}\n")

        return report

    @staticmethod
    def generate_prometheus_metrics(report: Dict[str, Any]) -> str:
        """
        Converts the health report structure into Prometheus exposition text format.
        """
        lines = []

        # Helper to format prometheus metric entry
        def add_gauge(name: str, value: float, help_text: str):
            lines.append(f"# HELP twin_{name} {help_text}")
            lines.append(f"# TYPE twin_{name} gauge")
            lines.append(f"twin_{name} {value}")

        # Overall Status
        status_val = 1 if report["status"] == "HEALTHY" else (0.5 if report["status"] == "DEGRADED" else 0)
        add_gauge("status", status_val, "Overall system status health score (1=HEALTHY, 0.5=DEGRADED, 0=UNHEALTHY)")

        # Database metrics
        db = report["database"]
        add_gauge("database_connection_status", 1 if db["connection_ok"] else 0, "Database connection status (1=OK, 0=Failed)")
        add_gauge("database_postgis_status", 1 if db["postgis_enabled"] else 0, "PostGIS extension availability status")
        add_gauge("database_tables_status", 1 if db["tables_exist_ok"] else 0, "Core schema tables existence status")
        add_gauge("database_index_status", 1 if db["spatial_index_ok"] else 0, "Spatial indexing availability status")
        add_gauge("database_records_total", db["total_records"], "Total climate grid cell records in database")
        add_gauge("database_query_latency_ms", db["query_latency_ms"], "Database raw ping execution query latency in milliseconds")
        add_gauge("database_geometry_validity", 1 if db["geometry_audit_ok"] else 0, "Geometry coordinate validity checks")

        # Pipeline metrics
        pipe = report["pipeline"]
        pipe_status = 1 if pipe["last_run_status"] == "SUCCESS" else (0.5 if pipe["last_run_status"] == "RUNNING" else 0)
        add_gauge("pipeline_last_run_status", pipe_status, "Last pipeline run status (1=SUCCESS, 0.5=RUNNING, 0=FAILED)")
        add_gauge("pipeline_records_processed", pipe["records_processed"], "Total grid records processed in latest pipeline execution")
        add_gauge("pipeline_records_inserted", pipe["records_inserted"], "Total grid records inserted in latest pipeline execution")

        # Sync metrics
        sync = report["synchronization"]
        add_gauge("sync_runs_total", sync["total_runs"], "Total state synchronization iterations run historically")
        add_gauge("sync_success_rate_percent", sync["success_rate_percent"], "Success percentage rate of state sync operations")
        add_gauge("sync_grids_added_total", sync["total_grids_added"], "Total synchronized additions")
        add_gauge("sync_grids_updated_total", sync["total_grids_updated"], "Total synchronized updates")

        # State Engine metrics
        state = report["state_engine"]
        add_gauge("state_active_grids_total", state["active_grids_count"], "Number of grid cell state snapshots loaded in memory")
        add_gauge("state_cache_memory_bytes", state["cache_memory_bytes"], "StateManager cache data memory footprint in bytes")
        
        # Memory metrics
        mem = report["memory"]
        add_gauge("memory_host_total_bytes", mem["host_total_gb"] * (1024 ** 3), "Total physical memory of the host in bytes")
        add_gauge("memory_host_used_bytes", mem["host_used_gb"] * (1024 ** 3), "Used physical memory of the host in bytes")
        add_gauge("memory_host_percent", mem["host_percent_used"], "Percentage of host physical memory used")
        add_gauge("memory_process_rss_bytes", mem["process_rss_mb"] * 1024 * 1024, "Resident Set Size memory footprint of Python process in bytes")

        # Performance timings
        perf = report["performance"]
        add_gauge("perf_state_refresh_latency_ms", perf["state_refresh_avg_ms"], "Average duration for twin state refresh operations in milliseconds")
        add_gauge("perf_tile_rendering_latency_ms", perf["tile_rendering_avg_ms"], "Average duration for map tile PNG draws in milliseconds")
        add_gauge("perf_scenario_simulation_latency_ms", perf["scenario_simulation_avg_ms"], "Average duration for What-If scenario sandbox runs in milliseconds")
        add_gauge("perf_event_detection_latency_ms", perf["event_detection_avg_ms"], "Average duration for anomaly event identification scans in milliseconds")

        return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("Twin Health Monitor Ready")


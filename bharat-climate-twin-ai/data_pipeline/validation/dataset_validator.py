import os
import json
import datetime
import logging
from typing import Dict, Any, List
import xarray as xr
import numpy as np

logger = logging.getLogger("climate_data_pipeline")

class DatasetValidator:
    """
    Validates climate telemetry datasets to verify structural integrity,
    file readability, supported extensions, corruption, and physical range values.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.supported_formats = config.get("paths", {}).get("supported_formats", [".nc", ".nc4", ".netcdf", ".grd"])
        self.temp_min = config.get("validation", {}).get("temperature", {}).get("min", -20.0)
        self.temp_max = config.get("validation", {}).get("temperature", {}).get("max", 55.0)
        self.rain_min = config.get("validation", {}).get("rainfall", {}).get("min", 0.0)
        self.rain_max = config.get("validation", {}).get("rainfall", {}).get("max", 1000.0)

    def validate_file(self, file_path: str) -> Dict[str, Any]:
        """
        Runs validation checks on a single dataset file.
        Returns a detailed report mapping parameters to validation outcomes.
        """
        filename = os.path.basename(file_path)
        logger.info(f"DatasetValidator: Validating file '{filename}'")
        
        report = {
            "file_path": file_path.replace("\\", "/"),
            "filename": filename,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "exists": False,
            "readable": False,
            "supported_extension": False,
            "corrupted": False,
            "invalid_dataset": False,
            "errors": [],
            "warnings": []
        }
        
        # 1. Check file existence
        if not os.path.exists(file_path):
            error_msg = f"File does not exist: {file_path}"
            logger.error(error_msg)
            report["errors"].append(error_msg)
            return report
        report["exists"] = True
        
        # 2. Check supported extension
        _, ext = os.path.splitext(filename.lower())
        if ext not in self.supported_formats:
            error_msg = f"Unsupported file extension: '{ext}'. Expected formats: {self.supported_formats}"
            logger.error(error_msg)
            report["errors"].append(error_msg)
            return report
        report["supported_extension"] = True
        
        # 3. Readability and Corruption Check
        try:
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                error_msg = f"File is empty (0 bytes): {file_path}"
                logger.error(error_msg)
                report["corrupted"] = True
                report["errors"].append(error_msg)
                return report
                
            # Perform formats specific validations
            if ext in [".nc", ".nc4", ".netcdf"]:
                try:
                    ds = xr.open_dataset(file_path)
                    
                    # Validate NetCDF structure
                    if not ds.data_vars:
                        report["invalid_dataset"] = True
                        report["errors"].append("NetCDF file contains no variables.")
                    
                    # Check for rainfall variables values
                    for var in ds.data_vars:
                        if var.lower() == "rainfall":
                            val_arr = ds[var].values
                            # Filter out NaNs for threshold checking
                            valid_vals = val_arr[~np.isnan(val_arr)]
                            if len(valid_vals) > 0:
                                v_min, v_max = np.min(valid_vals), np.max(valid_vals)
                                if v_min < self.rain_min or v_max > self.rain_max:
                                    report["warnings"].append(
                                        f"Rainfall values out of bounds: [{v_min}, {v_max}] mm. "
                                        f"Expected bounds: [{self.rain_min}, {self.rain_max}] mm."
                                    )
                    ds.close()
                except Exception as e:
                    report["corrupted"] = True
                    report["errors"].append(f"NetCDF parse error: {str(e)}")
                    return report
                    
            elif ext == ".grd":
                try:
                    data = np.fromfile(file_path, dtype=np.float32)
                    rows, cols = 31, 31
                    grid_size = rows * cols
                    
                    # Check grid alignment
                    if len(data) % grid_size != 0:
                        report["invalid_dataset"] = True
                        report["errors"].append(
                            f"GRD file size ({len(data)} float elements) is not a multiple of grid shape 31x31 ({grid_size})."
                        )
                    else:
                        # Extract valid values (ignoring 99.9 NoData sentinel)
                        valid_vals = data[data < 99.0]
                        if len(valid_vals) > 0:
                            v_min, v_max = np.min(valid_vals), np.max(valid_vals)
                            if v_min < self.temp_min or v_max > self.temp_max:
                                report["warnings"].append(
                                    f"Temperature values out of bounds: [{v_min}, {v_max}] C. "
                                    f"Expected bounds: [{self.temp_min}, {self.temp_max}] C."
                                )
                except Exception as e:
                    report["corrupted"] = True
                    report["errors"].append(f"Binary GRD parse error: {str(e)}")
                    return report
            
            report["readable"] = True
            logger.info(f"DatasetValidator: Validation SUCCESS for file '{filename}'")
        except Exception as e:
            report["corrupted"] = True
            report["errors"].append(f"General validation error: {str(e)}")
            logger.error(f"DatasetValidator: Validation CRASH for file '{filename}': {str(e)}")
            
        return report

    def generate_report(self, reports: List[Dict[str, Any]], report_path: str) -> Dict[str, Any]:
        """
        Consolidates validation records from multiple files and writes validation_report.json.
        """
        overall_status = "PASS"
        for r in reports:
            if r["errors"] or r["corrupted"] or r["invalid_dataset"]:
                overall_status = "FAIL"
                break
                
        consolidated = {
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "overall_status": overall_status,
            "total_files_validated": len(reports),
            "files": {r["filename"]: r for r in reports}
        }
        
        # Ensure log folder exists
        log_dir = os.path.dirname(report_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
            
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(consolidated, f, indent=2)
            
        logger.info(f"DatasetValidator: Consolidated validation report saved to '{report_path}'. Status: {overall_status}")
        return consolidated

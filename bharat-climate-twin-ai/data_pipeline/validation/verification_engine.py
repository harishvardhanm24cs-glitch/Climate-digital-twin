import os
import re
import pandas as pd
import numpy as np
import datetime
import logging
from typing import Dict, Any, Tuple, List

logger = logging.getLogger("climate_data_pipeline")

class ClimateDatasetVerifier:
    """
    Verification Engine for climate datasets. Evaluates missing values, duplicate records,
    coordinate ranges, rainfall limits, physical temperatures, grid ID mappings, date consistency,
    and WKT point geometries.
    """

    def __init__(self):
        # Coordinates bounds configuration
        self.master_bounds = {
            "min_lat": 5.0,
            "max_lat": 40.0,
            "min_lon": 60.0,
            "max_lon": 100.0
        }
        self.tn_bounds = {
            "min_lat": 8.0,
            "max_lat": 13.6,
            "min_lon": 76.25,
            "max_lon": 80.35
        }
        
        # Value boundaries configuration
        self.temp_min = -10.0
        self.temp_max = 60.0
        self.rain_min = 0.0
        self.rain_max = 2000.0 # Extreme warning limit

    def verify_master_dataset(self, file_path: str) -> Dict[str, Any]:
        """
        Executes checks on climate_master.csv.
        """
        logger.info(f"ClimateDatasetVerifier: Auditing master dataset '{file_path}'")
        
        report = {
            "file_name": os.path.basename(file_path),
            "file_path": file_path.replace("\\", "/"),
            "status": "PASS",
            "record_count": 0,
            "health_score": 100.0,
            "checks": {}
        }

        if not os.path.exists(file_path):
            report["status"] = "FAIL"
            report["checks"]["file_existence"] = {
                "status": "FAIL",
                "message": f"File not found: {file_path}"
            }
            return report

        try:
            df = pd.read_csv(file_path)
            total_records = len(df)
            report["record_count"] = total_records
            
            if total_records == 0:
                report["status"] = "FAIL"
                report["checks"]["content"] = {
                    "status": "FAIL",
                    "message": "Dataset is empty."
                }
                return report

            # Initialize tracking mask of failed records (True means critical issue in that row)
            failed_mask = pd.Series(False, index=df.index)

            # 1. Missing Values (Critical for date/lat/lon, expected warning for rainfall/temp)
            missing_counts = df.isnull().sum().to_dict()
            missing_pct = {col: round((count / total_records) * 100, 4) for col, count in missing_counts.items()}
            
            critical_missing = False
            for col in ["date", "latitude", "longitude"]:
                if col in missing_counts and missing_counts[col] > 0:
                    critical_missing = True
                    failed_mask.loc[df[col].isnull()] = True
            
            report["checks"]["missing_values"] = {
                "status": "FAIL" if critical_missing else "PASS",
                "counts": missing_counts,
                "percentages": missing_pct,
                "details": f"Critical missing in date/lat/lon: {critical_missing}"
            }

            # 2. Duplicate Records (Critical)
            dup_mask = df.duplicated(subset=["date", "latitude", "longitude"], keep=False)
            dup_count = dup_mask.sum()
            if dup_count > 0:
                failed_mask.loc[dup_mask] = True
                
            report["checks"]["duplicates"] = {
                "status": "FAIL" if dup_count > 0 else "PASS",
                "count": int(dup_count),
                "details": f"Found {dup_count} duplicate coordinate-date records."
            }

            # 3. Invalid Coordinates (Critical)
            lat_invalid = (df["latitude"] < self.master_bounds["min_lat"]) | (df["latitude"] > self.master_bounds["max_lat"]) | df["latitude"].isnull()
            lon_invalid = (df["longitude"] < self.master_bounds["min_lon"]) | (df["longitude"] > self.master_bounds["max_lon"]) | df["longitude"].isnull()
            coord_invalid_mask = lat_invalid | lon_invalid
            coord_invalid_count = coord_invalid_mask.sum()
            
            if coord_invalid_count > 0:
                failed_mask.loc[coord_invalid_mask] = True
                
            report["checks"]["coordinates"] = {
                "status": "FAIL" if coord_invalid_count > 0 else "PASS",
                "invalid_count": int(coord_invalid_count),
                "details": f"Coordinates outside India bounding box: {coord_invalid_count} records."
            }

            # 4. Invalid Rainfall (Critical if negative, warning if extremely high)
            rain_neg_mask = (df["rainfall"] < self.rain_min)
            rain_extreme_mask = (df["rainfall"] > self.rain_max)
            rain_invalid_count = rain_neg_mask.sum()
            rain_extreme_count = rain_extreme_mask.sum()
            
            if rain_invalid_count > 0:
                failed_mask.loc[rain_neg_mask] = True
                
            report["checks"]["rainfall"] = {
                "status": "FAIL" if rain_invalid_count > 0 else "PASS",
                "invalid_count": int(rain_invalid_count),
                "extreme_warnings_count": int(rain_extreme_count),
                "details": f"Negative rainfall: {rain_invalid_count} rows. Extreme values (>2000mm): {rain_extreme_count} rows."
            }

            # 5. Invalid Temperatures (Critical if outside bounds or max < min)
            temp_oob_mask = (
                (df["max_temperature"] < self.temp_min) | (df["max_temperature"] > self.temp_max) |
                (df["min_temperature"] < self.temp_min) | (df["min_temperature"] > self.temp_max)
            )
            temp_range_inv_mask = (df["max_temperature"] < df["min_temperature"])
            
            temp_invalid_count = (temp_oob_mask | temp_range_inv_mask).sum()
            if temp_invalid_count > 0:
                failed_mask.loc[temp_oob_mask | temp_range_inv_mask] = True
                
            report["checks"]["temperatures"] = {
                "status": "FAIL" if temp_invalid_count > 0 else "PASS",
                "invalid_count": int(temp_invalid_count),
                "out_of_physical_bounds": int(temp_oob_mask.sum()),
                "max_less_than_min": int(temp_range_inv_mask.sum()),
                "details": f"Out of physical range: {temp_oob_mask.sum()} rows. Max temp < Min temp: {temp_range_inv_mask.sum()} rows."
            }

            # 6. Date Consistency (Critical)
            # Match ISO format strictly: YYYY-MM-DD
            iso_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
            date_strings = df["date"].astype(str)
            format_ok = date_strings.apply(lambda d: bool(iso_pattern.match(d)))
            
            # Coerce dates to check validity
            parsed_dates = pd.to_datetime(df["date"], errors="coerce")
            parse_ok = parsed_dates.notnull()
            
            # Check year range
            year_ok = parsed_dates.apply(lambda d: 2020 <= d.year <= 2026 if pd.notnull(d) else False)
            
            date_invalid_mask = (~format_ok) | (~parse_ok) | (~year_ok)
            date_invalid_count = date_invalid_mask.sum()
            
            if date_invalid_count > 0:
                failed_mask.loc[date_invalid_mask] = True
                
            report["checks"]["dates"] = {
                "status": "FAIL" if date_invalid_count > 0 else "PASS",
                "invalid_count": int(date_invalid_count),
                "details": f"Invalid date formats or values: {date_invalid_count} rows."
            }

            # Finalize Health Score
            failed_rows = failed_mask.sum()
            health_score = round(100.0 * (1.0 - (failed_rows / total_records)), 4)
            report["health_score"] = health_score
            
            # If any critical check failed, overall status is FAIL
            critical_checks = ["duplicates", "coordinates", "rainfall", "temperatures", "dates", "missing_values"]
            for c in critical_checks:
                if report["checks"][c]["status"] == "FAIL":
                    report["status"] = "FAIL"

        except Exception as e:
            logger.error(f"Error executing validation on master dataset: {str(e)}", exc_info=True)
            report["status"] = "FAIL"
            report["checks"]["execution"] = {
                "status": "FAIL",
                "message": f"Verification execution crashed: {str(e)}"
            }

        return report

    def verify_tn_grid_dataset(self, file_path: str) -> Dict[str, Any]:
        """
        Executes checks on tamil_nadu_climate_grid.csv.
        """
        logger.info(f"ClimateDatasetVerifier: Auditing Tamil Nadu grid dataset '{file_path}'")
        
        report = {
            "file_name": os.path.basename(file_path),
            "file_path": file_path.replace("\\", "/"),
            "status": "PASS",
            "record_count": 0,
            "health_score": 100.0,
            "checks": {}
        }

        if not os.path.exists(file_path):
            report["status"] = "FAIL"
            report["checks"]["file_existence"] = {
                "status": "FAIL",
                "message": f"File not found: {file_path}"
            }
            return report

        try:
            df = pd.read_csv(file_path)
            total_records = len(df)
            report["record_count"] = total_records
            
            if total_records == 0:
                report["status"] = "FAIL"
                report["checks"]["content"] = {
                    "status": "FAIL",
                    "message": "Dataset is empty."
                }
                return report

            failed_mask = pd.Series(False, index=df.index)

            # 1. Missing Values (Critical for grid_id, date, latitude, longitude, geom_wkt)
            missing_counts = df.isnull().sum().to_dict()
            missing_pct = {col: round((count / total_records) * 100, 4) for col, count in missing_counts.items()}
            
            critical_cols = ["grid_id", "date", "latitude", "longitude", "geom_wkt"]
            critical_missing = False
            for col in critical_cols:
                if col in missing_counts and missing_counts[col] > 0:
                    critical_missing = True
                    failed_mask.loc[df[col].isnull()] = True
            
            report["checks"]["missing_values"] = {
                "status": "FAIL" if critical_missing else "PASS",
                "counts": missing_counts,
                "percentages": missing_pct,
                "details": f"Critical missing fields: {critical_missing}"
            }

            # 2. Duplicate Records (Critical)
            # A grid cell must have only one record per date.
            dup_grid_date = df.duplicated(subset=["grid_id", "date"], keep=False)
            dup_coord_date = df.duplicated(subset=["latitude", "longitude", "date"], keep=False)
            dup_count = (dup_grid_date | dup_coord_date).sum()
            
            if dup_count > 0:
                failed_mask.loc[dup_grid_date | dup_coord_date] = True
                
            report["checks"]["duplicates"] = {
                "status": "FAIL" if dup_count > 0 else "PASS",
                "count": int(dup_count),
                "dup_grid_date_count": int(dup_grid_date.sum()),
                "dup_coord_date_count": int(dup_coord_date.sum()),
                "details": f"Duplicate coordinates-date: {dup_coord_date.sum()}. Duplicate grid_id-date: {dup_grid_date.sum()}."
            }

            # 3. Invalid Coordinates (Critical - must be within Tamil Nadu bounds)
            lat_invalid = (df["latitude"] < self.tn_bounds["min_lat"]) | (df["latitude"] > self.tn_bounds["max_lat"]) | df["latitude"].isnull()
            lon_invalid = (df["longitude"] < self.tn_bounds["min_lon"]) | (df["longitude"] > self.tn_bounds["max_lon"]) | df["longitude"].isnull()
            coord_invalid_mask = lat_invalid | lon_invalid
            coord_invalid_count = coord_invalid_mask.sum()
            
            if coord_invalid_count > 0:
                failed_mask.loc[coord_invalid_mask] = True
                
            report["checks"]["coordinates"] = {
                "status": "FAIL" if coord_invalid_count > 0 else "PASS",
                "invalid_count": int(coord_invalid_count),
                "details": f"Coordinates outside Tamil Nadu bounding box: {coord_invalid_count} records."
            }

            # 4. Invalid Rainfall (Critical if negative, warning if extremely high)
            rain_neg_mask = (df["rainfall"] < self.rain_min)
            rain_extreme_mask = (df["rainfall"] > self.rain_max)
            rain_invalid_count = rain_neg_mask.sum()
            rain_extreme_count = rain_extreme_mask.sum()
            
            if rain_invalid_count > 0:
                failed_mask.loc[rain_neg_mask] = True
                
            report["checks"]["rainfall"] = {
                "status": "FAIL" if rain_invalid_count > 0 else "PASS",
                "invalid_count": int(rain_invalid_count),
                "extreme_warnings_count": int(rain_extreme_count),
                "details": f"Negative rainfall: {rain_invalid_count} rows. Extreme values (>2000mm): {rain_extreme_count} rows."
            }

            # 5. Invalid Temperatures (Critical - check physical ranges, range diff, and max >= min)
            temp_oob_mask = (
                (df["max_temperature"] < self.temp_min) | (df["max_temperature"] > self.temp_max) |
                (df["min_temperature"] < self.temp_min) | (df["min_temperature"] > self.temp_max)
            )
            temp_range_inv_mask = (df["max_temperature"] < df["min_temperature"])
            
            # Check temp range calculation: max_temp - min_temp should equal temperature_range
            diff_mask = pd.Series(False, index=df.index)
            valid_temps = df["max_temperature"].notnull() & df["min_temperature"].notnull()
            if valid_temps.any():
                expected_range = (df.loc[valid_temps, "max_temperature"] - df.loc[valid_temps, "min_temperature"]).round(2)
                diff_mask.loc[valid_temps] = (df.loc[valid_temps, "temperature_range"] - expected_range).abs() > 0.01

            temp_invalid_count = (temp_oob_mask | temp_range_inv_mask | diff_mask).sum()
            if temp_invalid_count > 0:
                failed_mask.loc[temp_oob_mask | temp_range_inv_mask | diff_mask] = True
                
            report["checks"]["temperatures"] = {
                "status": "FAIL" if temp_invalid_count > 0 else "PASS",
                "invalid_count": int(temp_invalid_count),
                "out_of_physical_bounds": int(temp_oob_mask.sum()),
                "max_less_than_min": int(temp_range_inv_mask.sum()),
                "calculation_errors": int(diff_mask.sum()),
                "details": f"OOB: {temp_oob_mask.sum()}, Max < Min: {temp_range_inv_mask.sum()}, Range error: {diff_mask.sum()}."
            }

            # 6. Grid ID Uniqueness & Form Integrity (Critical)
            # Match grid ID format: TN_GRID_000001
            grid_pattern = re.compile(r"^TN_GRID_\d{6}$")
            grid_strings = df["grid_id"].astype(str)
            format_ok = grid_strings.apply(lambda g: bool(grid_pattern.match(g)))
            format_failed_count = (~format_ok).sum()
            
            # Check ID mapping consistency: one grid ID must only point to exactly one unique (latitude, longitude)
            grid_coord_mappings = df.groupby("grid_id")[["latitude", "longitude"]].nunique()
            inconsistent_grids = grid_coord_mappings[(grid_coord_mappings["latitude"] > 1) | (grid_coord_mappings["longitude"] > 1)].index.tolist()
            inconsistent_rows = df[df["grid_id"].isin(inconsistent_grids)].index if inconsistent_grids else pd.Index([])
            
            grid_invalid_count = format_failed_count + len(inconsistent_rows)
            if grid_invalid_count > 0:
                failed_mask.loc[(~format_ok) | df.index.isin(inconsistent_rows)] = True
                
            report["checks"]["grid_id_integrity"] = {
                "status": "FAIL" if grid_invalid_count > 0 else "PASS",
                "invalid_count": int(grid_invalid_count),
                "format_failures": int(format_failed_count),
                "inconsistent_mapping_grids": inconsistent_grids,
                "details": f"Format errors: {format_failed_count}. Inconsistent spatial mapping IDs: {len(inconsistent_grids)}."
            }

            # 7. Date Consistency (Critical)
            iso_pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
            date_strings = df["date"].astype(str)
            date_format_ok = date_strings.apply(lambda d: bool(iso_pattern.match(d)))
            parsed_dates = pd.to_datetime(df["date"], errors="coerce")
            parse_ok = parsed_dates.notnull()
            
            # Check date bounds
            year_ok = parsed_dates.apply(lambda d: 2020 <= d.year <= 2026 if pd.notnull(d) else False)
            
            date_invalid_mask = (~date_format_ok) | (~parse_ok) | (~year_ok)
            date_invalid_count = date_invalid_mask.sum()
            
            if date_invalid_count > 0:
                failed_mask.loc[date_invalid_mask] = True
                
            report["checks"]["dates"] = {
                "status": "FAIL" if date_invalid_count > 0 else "PASS",
                "invalid_count": int(date_invalid_count),
                "details": f"Invalid date formats or values: {date_invalid_count} rows."
            }

            # 8. PostGIS WKT Point Geometry Consistency (Critical)
            # Expected format: SRID=4326;POINT(longitude latitude)
            # Longitude is listed first. Geometries should round to 4 decimals.
            # Example: SRID=4326;POINT(76.2500 8.0000)
            wkt_pattern = re.compile(r"^SRID=4326;POINT\(-?\d{1,3}\.\d{4} -?\d{1,2}\.\d{4}\)$")
            wkt_strings = df["geom_wkt"].astype(str)
            wkt_format_ok = wkt_strings.apply(lambda w: bool(wkt_pattern.match(w)))
            wkt_format_failures = (~wkt_format_ok).sum()
            
            # Check coordination values align with WKT
            wkt_alignment_failures = 0
            wkt_alignment_mask = pd.Series(False, index=df.index)
            
            # Verify coordinates mapped inside string correspond to lat/lon fields
            # Extract numbers from geom_wkt
            wkt_numbers = df["geom_wkt"].apply(lambda w: [float(x) for x in re.findall(r"[-+]?\d*\.\d+|\d+", w)] if pd.notnull(w) else [])
            
            # A valid point WKT parsed should have: [4326, longitude, latitude]
            def check_alignment(row_idx, nums):
                if len(nums) != 3 or nums[0] != 4326:
                    return True # Failed alignment/format
                lon_val = nums[1]
                lat_val = nums[2]
                row_lat = df.loc[row_idx, "latitude"]
                row_lon = df.loc[row_idx, "longitude"]
                return abs(lon_val - row_lon) > 0.0001 or abs(lat_val - row_lat) > 0.0001

            alignment_check = [check_alignment(idx, nums) for idx, nums in zip(df.index, wkt_numbers)]
            wkt_alignment_mask = pd.Series(alignment_check, index=df.index)
            wkt_alignment_failures = wkt_alignment_mask.sum()
            
            wkt_invalid_count = wkt_format_failures + wkt_alignment_failures
            if wkt_invalid_count > 0:
                failed_mask.loc[(~wkt_format_ok) | wkt_alignment_mask] = True
                
            report["checks"]["wkt_consistency"] = {
                "status": "FAIL" if wkt_invalid_count > 0 else "PASS",
                "invalid_count": int(wkt_invalid_count),
                "format_failures": int(wkt_format_failures),
                "alignment_failures": int(wkt_alignment_failures),
                "details": f"WKT Format errors: {wkt_format_failures}. Coordinate alignments: {wkt_alignment_failures}."
            }

            # Finalize Health Score
            failed_rows = failed_mask.sum()
            health_score = round(100.0 * (1.0 - (failed_rows / total_records)), 4)
            report["health_score"] = health_score
            
            # If any critical check failed, overall status is FAIL
            critical_checks = [
                "duplicates", "coordinates", "rainfall", "temperatures", 
                "grid_id_integrity", "dates", "wkt_consistency", "missing_values"
            ]
            for c in critical_checks:
                if report["checks"][c]["status"] == "FAIL":
                    report["status"] = "FAIL"

        except Exception as e:
            logger.error(f"Error executing validation on Tamil Nadu grid dataset: {str(e)}", exc_info=True)
            report["status"] = "FAIL"
            report["checks"]["execution"] = {
                "status": "FAIL",
                "message": f"Verification execution crashed: {str(e)}"
            }

        return report

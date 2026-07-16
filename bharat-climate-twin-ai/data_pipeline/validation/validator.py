import pandas as pd
from typing import Dict, Any, Tuple

# Logger setup
import logging
logger = logging.getLogger("climate_data_pipeline")


class DataValidator:
    """
    Validates climate telemetry datasets to verify structural integrity
    and physiological physical bounds (IPCC limits).
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.temp_min = config["validation"]["temperature"]["min"]
        self.temp_max = config["validation"]["temperature"]["max"]
        self.rain_min = config["validation"]["rainfall"]["min"]
        self.rain_max = config["validation"]["rainfall"]["max"]

    def validate_dataset(self, df: pd.DataFrame, value_col: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Runs comprehensive checks: missing values, duplicates, date formats, and values range boundaries.
        Returns:
            Tuple[bool, Dict[str, Any]]: (is_valid, validation_report)
        """
        logger.info(f"Initiating validation checks for column: {value_col}")
        
        report = {
            "value_column": value_col,
            "total_records": len(df),
            "missing_values_count": 0,
            "duplicate_records_count": 0,
            "invalid_dates_count": 0,
            "out_of_bounds_count": 0,
            "failures": []
        }
        
        # 1. Verify required columns
        required_cols = {"date", "region", value_col}
        missing_cols = required_cols - set(df.columns)
        if missing_cols:
            error_msg = f"Missing required columns: {missing_cols}"
            logger.error(error_msg)
            report["failures"].append(error_msg)
            return False, report

        # 2. Check missing values
        null_count = df[value_col].isnull().sum()
        report["missing_values_count"] = int(null_count)
        if null_count > 0:
            logger.warning(f"Detected {null_count} missing values in {value_col}")

        # 3. Check duplicate records on (region, date)
        dup_count = df.duplicated(subset=["region", "date"]).sum()
        report["duplicate_records_count"] = int(dup_count)
        if dup_count > 0:
            logger.warning(f"Detected {dup_count} duplicate region-date records")

        # 4. Verify date format (expecting YYYY-MM-DD)
        try:
            converted_dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
            invalid_dates = converted_dates.isna().sum()
            report["invalid_dates_count"] = int(invalid_dates)
            if invalid_dates > 0:
                logger.warning(f"Detected {invalid_dates} records with invalid/unrecognized date formats")
        except Exception as e:
            logger.error(f"Failed to parsing date formats during validation: {str(e)}")
            report["failures"].append(f"Date validation crash: {str(e)}")
            return False, report

        # 5. Verify physical value thresholds
        if value_col == "rainfall":
            # Check range
            out_bounds = df[(df[value_col] < self.rain_min) | (df[value_col] > self.rain_max)]
            report["out_of_bounds_count"] = len(out_bounds)
            if len(out_bounds) > 0:
                msg = f"Detected {len(out_bounds)} rainfall values outside [{self.rain_min}, {self.rain_max}] mm"
                logger.warning(msg)
                report["failures"].append(msg)
        elif value_col in ["max_temp", "min_temp"]:
            # Check range
            out_bounds = df[(df[value_col] < self.temp_min) | (df[value_col] > self.temp_max)]
            report["out_of_bounds_count"] = len(out_bounds)
            if len(out_bounds) > 0:
                msg = f"Detected {len(out_bounds)} temperature values outside [{self.temp_min}, {self.temp_max}] °C"
                logger.warning(msg)
                report["failures"].append(msg)

        # Dataset is valid if no critical failures are appended (out of bounds is a warning/failure depending on strictness)
        # We let the cleaner handle nulls/duplicates, so those aren't hard block fails unless severe structure errors exist
        is_valid = len(report["failures"]) == 0
        logger.info(f"Validation completed for {value_col}. Status: {'PASSED' if is_valid else 'FAILED'}")
        
        return is_valid, report

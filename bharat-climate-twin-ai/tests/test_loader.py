import os
import sys
import unittest
import tempfile
import numpy as np
import pandas as pd
import xarray as xr
import yaml
import contextlib
import io

# Add root folder to sys.path to enable backend and data_pipeline imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_pipeline.ingestion.loader import LoaderFactory
from data_pipeline.ingestion.rainfall_loader import RainfallLoader
from data_pipeline.ingestion.temperature_loader import TemperatureLoader
from data_pipeline.validation.dataset_validator import DatasetValidator
from data_pipeline.monitoring.logger import setup_logger

class TestETLLoader(unittest.TestCase):
    
    def setUp(self):
        # Locate project paths or setup temporary configurations
        self.config_path = os.path.join(PROJECT_ROOT, "config.yaml")
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
            
        self.validator = DatasetValidator(self.config)
        self.test_dir = tempfile.TemporaryDirectory()
        
    def tearDown(self):
        self.test_dir.cleanup()
        
    def test_configuration(self):
        """Verify that configuration keys are present."""
        self.assertIn("paths", self.config)
        self.assertIn("database", self.config)
        self.assertIn("validation", self.config)
        self.assertIn("logging", self.config)
        
        paths = self.config["paths"]
        self.assertIn("rainfall_dir", paths)
        self.assertIn("max_temp_dir", paths)
        self.assertIn("min_temp_dir", paths)
        self.assertIn("supported_formats", paths)
        
    def test_loader_factory(self):
        """Verify that LoaderFactory resolves files to correct loaders."""
        nc_loader = LoaderFactory.get_loader("sample_rain.nc", self.config)
        self.assertIsInstance(nc_loader, RainfallLoader)
        
        grd_loader = LoaderFactory.get_loader("sample_temp.grd", self.config)
        self.assertIsInstance(grd_loader, TemperatureLoader)
        
        with self.assertRaises(ValueError):
            LoaderFactory.get_loader("unsupported.csv", self.config)
            
    def test_logging(self):
        """Verify that logger initializes and writes file entries."""
        import logging
        temp_log_path = os.path.join(self.test_dir.name, "test_pipeline.log")
        logger_obj = logging.getLogger("climate_data_pipeline")
        logger_obj.handlers.clear()
        
        logger = setup_logger(log_file=temp_log_path)
        logger.info("Test log entry")
        
        self.assertTrue(os.path.exists(temp_log_path))
        with open(temp_log_path, "r", encoding="utf-8") as lf:
             content = lf.read()
             self.assertIn("Test log entry", content)
             
        # Close and release file handlers to prevent PermissionError when cleaning up temp directory
        for handler in list(logger.handlers):
            handler.close()
            logger.removeHandler(handler)
            
    def test_dataset_validator_extension_and_existence(self):
        """Verify file existence and extension check in DatasetValidator."""
        # Non-existent file
        missing_file = os.path.join(self.test_dir.name, "does_not_exist.nc")
        rep1 = self.validator.validate_file(missing_file)
        self.assertFalse(rep1["exists"])
        self.assertIn("does_not_exist.nc", rep1["errors"][0])
        
        # Unsupported extension
        unsupported_file = os.path.join(self.test_dir.name, "data.csv")
        with open(unsupported_file, "w") as f:
            f.write("dummy")
        rep2 = self.validator.validate_file(unsupported_file)
        self.assertTrue(rep2["exists"])
        self.assertFalse(rep2["supported_extension"])
        self.assertIn("csv", rep2["errors"][0])
        
    def test_corrupted_dataset_validator(self):
        """Verify empty file detection as corrupted."""
        empty_nc = os.path.join(self.test_dir.name, "empty.nc")
        with open(empty_nc, "wb") as f:
            pass  # Create empty file
            
        rep = self.validator.validate_file(empty_nc)
        self.assertTrue(rep["corrupted"])
        self.assertIn("empty", rep["errors"][0])
        
    def test_temperature_loader_and_grd_validation(self):
        """Verify binary GRD file loading and grid validation."""
        # Write valid GRD format (1 day, 31x31 float elements)
        rows, cols = 31, 31
        grid_size = rows * cols
        dummy_grd_data = np.random.uniform(10.0, 40.0, grid_size).astype(np.float32)
        
        grd_path = os.path.join(self.test_dir.name, "Maxtemp_MaxT_2024.GRD")
        dummy_grd_data.tofile(grd_path)
        
        # Ingestion test
        loader = TemperatureLoader(self.config)
        dataset = loader.load(grd_path)
        self.assertEqual(dataset.rows, 31)
        self.assertEqual(dataset.cols, 31)
        self.assertEqual(dataset.days, 1)
        self.assertEqual(dataset.parameter, "max_temperature")
        self.assertEqual(dataset.year, 2024)
        
        # Validation test
        rep = self.validator.validate_file(grd_path)
        self.assertTrue(rep["exists"])
        self.assertTrue(rep["readable"])
        self.assertFalse(rep["corrupted"])
        self.assertFalse(rep["invalid_dataset"])
        self.assertEqual(len(rep["errors"]), 0)
        
        # Verify misaligned size check
        bad_grd_data = np.random.uniform(10.0, 40.0, 500).astype(np.float32)
        bad_grd_path = os.path.join(self.test_dir.name, "Maxtemp_MaxT_2024_bad.GRD")
        bad_grd_data.tofile(bad_grd_path)
        
        rep_bad = self.validator.validate_file(bad_grd_path)
        self.assertTrue(rep_bad["invalid_dataset"])
        self.assertIn("not a multiple of grid shape 31x31", rep_bad["errors"][0])

    def test_standardizer_methods(self):
        """Verify the ClimateDatasetStandardizer formatting and precision functions."""
        from data_pipeline.transformation.standardizer import ClimateDatasetStandardizer
        
        # Test dates
        dates = pd.Series(["2022-01-01 00:00:00", "2023/12/31", "2024-02-29"])
        std_dates = ClimateDatasetStandardizer.standardize_dates(dates)
        self.assertEqual(std_dates.iloc[0], "2022-01-01")
        self.assertEqual(std_dates.iloc[1], "2023-12-31")
        self.assertEqual(std_dates.iloc[2], "2024-02-29")
        
        # Test coordinates precision
        coords = pd.Series([12.345678, 28.0, 77.123])
        std_coords = ClimateDatasetStandardizer.standardize_coordinate_precision(coords, 4)
        self.assertEqual(std_coords.iloc[0], 12.3457)
        self.assertEqual(std_coords.iloc[1], 28.0)
        self.assertEqual(std_coords.iloc[2], 77.1230)
        
        # Test numeric precision
        vals = pd.Series([1.2345, 0.0, 99.9])
        std_vals = ClimateDatasetStandardizer.standardize_numeric_precision(vals, 2)
        self.assertEqual(std_vals.iloc[0], 1.23)
        self.assertEqual(std_vals.iloc[1], 0.00)
        self.assertEqual(std_vals.iloc[2], 99.90)
        
        # Test temperature sentinels mapping
        temps = pd.Series([25.4, 99.9, -5.2, 100.2])
        sanitized = ClimateDatasetStandardizer.sanitize_temperature_sentinels(temps, 99.0)
        self.assertTrue(np.isnan(sanitized.iloc[1]))
        self.assertTrue(np.isnan(sanitized.iloc[3]))
        self.assertEqual(sanitized.iloc[0], 25.4)
        self.assertEqual(sanitized.iloc[2], -5.2)

    def test_transformation_engine_merging(self):
        """Verify the ClimateTransformationEngine joins datasets correctly."""
        from data_pipeline.transformation.engine import ClimateTransformationEngine
        
        rain_data = pd.DataFrame({
            "date": ["2022-01-01", "2022-01-02"],
            "latitude": [10.0, 10.0],
            "longitude": [70.0, 70.0],
            "rainfall": [5.2, 0.0]
        })
        
        max_data = pd.DataFrame({
            "date": ["2022-01-01", "2022-01-03"],
            "latitude": [10.0, 20.0],
            "longitude": [70.0, 80.0],
            "max_temperature": [32.5, 30.0]
        })
        
        min_data = pd.DataFrame({
            "date": ["2022-01-01", "2022-01-02"],
            "latitude": [10.0, 10.0],
            "longitude": [70.0, 70.0],
            "min_temperature": [18.0, 19.5]
        })
        
        engine = ClimateTransformationEngine()
        master_df, report = engine.merge(rain_data, max_data, min_data)
        
        self.assertEqual(len(master_df), 3)
        self.assertEqual(list(master_df.columns), ["date", "latitude", "longitude", "rainfall", "max_temperature", "min_temperature"])
        
        # Row 0: 2022-01-01, lat 10, lon 70 (all three present)
        row0 = master_df[(master_df["date"] == "2022-01-01") & (master_df["latitude"] == 10.0)]
        self.assertEqual(row0["rainfall"].iloc[0], 5.2)
        self.assertEqual(row0["max_temperature"].iloc[0], 32.5)
        self.assertEqual(row0["min_temperature"].iloc[0], 18.0)
        
        # Row 1: 2022-01-02, lat 10, lon 70 (no max temp)
        row1 = master_df[(master_df["date"] == "2022-01-02") & (master_df["latitude"] == 10.0)]
        self.assertEqual(row1["rainfall"].iloc[0], 0.0)
        self.assertTrue(np.isnan(row1["max_temperature"].iloc[0]))
        self.assertEqual(row1["min_temperature"].iloc[0], 19.5)

    def test_geospatial_grid_engine(self):
        """Verify GeospatialGridEngine properties, filtering boundaries, and grid ID indexing."""
        from data_pipeline.geospatial.grid_engine import GeospatialGridEngine
        
        # Test properties
        engine = GeospatialGridEngine(resolution=0.25)
        self.assertEqual(engine.resolution, 0.25)
        self.assertEqual(engine.tn_bounds["min_lat"], 8.0)
        self.assertEqual(engine.tn_bounds["max_lat"], 13.6)
        self.assertEqual(engine.tn_bounds["min_lon"], 76.25)
        self.assertEqual(engine.tn_bounds["max_lon"], 80.35)
        
        # Test boundaries (filtering)
        self.assertTrue(engine.is_within_tamil_nadu(10.0, 78.0))   # Inside
        self.assertTrue(engine.is_within_tamil_nadu(8.0, 76.25))   # Edge
        self.assertTrue(engine.is_within_tamil_nadu(13.6, 80.35))  # Edge
        self.assertFalse(engine.is_within_tamil_nadu(7.9, 78.0))   # Too south
        self.assertFalse(engine.is_within_tamil_nadu(13.7, 78.0))  # Too north
        self.assertFalse(engine.is_within_tamil_nadu(10.0, 76.2))  # Too west
        self.assertFalse(engine.is_within_tamil_nadu(10.0, 80.4))  # Too east
        
        # Test WKT point formatting
        wkt = engine.to_wkt_point(11.123456, 78.987654)
        self.assertEqual(wkt, "SRID=4326;POINT(78.9877 11.1235)")
        
        # Test discretization & grid ID indexing
        sample_data = pd.DataFrame({
            "date": ["2022-01-01", "2022-01-01", "2022-01-01", "2022-01-02"],
            "latitude": [10.0, 12.0, 6.0, 10.0],  # 6.0 is outside Tamil Nadu
            "longitude": [78.0, 79.0, 77.0, 78.0],
            "rainfall": [1.234, 5.0, 10.0, 2.0],
            "max_temperature": [35.567, 30.0, 28.0, 36.0],
            "min_temperature": [24.123, 20.0, 18.0, 24.0]
        })
        
        gridded_df = engine.discretize_records(sample_data)
        
        self.assertEqual(len(gridded_df), 3)  # TN_GRID_000001 (2022-01-01 & 2022-01-02) and TN_GRID_000002 (2022-01-01)
        
        # Check TN_GRID_000001 at 2022-01-01
        row1 = gridded_df[(gridded_df["grid_id"] == "TN_GRID_000001") & (gridded_df["date"] == "2022-01-01")]
        self.assertEqual(len(row1), 1)
        self.assertEqual(row1["latitude"].iloc[0], 10.0)
        self.assertEqual(row1["longitude"].iloc[0], 78.0)
        self.assertEqual(row1["rainfall"].iloc[0], 1.23) # rounded to 2 decimals
        self.assertEqual(row1["max_temperature"].iloc[0], 35.57) # rounded
        self.assertEqual(row1["min_temperature"].iloc[0], 24.12) # rounded
        self.assertEqual(row1["temperature_range"].iloc[0], 11.45) # 35.57 - 24.12 = 11.45
        self.assertEqual(row1["geom_wkt"].iloc[0], "SRID=4326;POINT(78.0000 10.0000)")
        
        # Check TN_GRID_000002 at 2022-01-01
        row2 = gridded_df[(gridded_df["grid_id"] == "TN_GRID_000002") & (gridded_df["date"] == "2022-01-01")]
        self.assertEqual(len(row2), 1)
        self.assertEqual(row2["latitude"].iloc[0], 12.0)
        self.assertEqual(row2["longitude"].iloc[0], 79.0)
        self.assertEqual(row2["rainfall"].iloc[0], 5.0)
        self.assertEqual(row2["max_temperature"].iloc[0], 30.0)
        self.assertEqual(row2["min_temperature"].iloc[0], 20.0)
        self.assertEqual(row2["temperature_range"].iloc[0], 10.0)
        self.assertEqual(row2["geom_wkt"].iloc[0], "SRID=4326;POINT(79.0000 12.0000)")
        
        # Check empty data scenario
        empty_data = pd.DataFrame(columns=["date", "latitude", "longitude", "rainfall", "max_temperature", "min_temperature"])
        empty_res = engine.discretize_records(empty_data)
        self.assertEqual(len(empty_res), 0)
        self.assertEqual(list(empty_res.columns), [
            "grid_id", "date", "latitude", "longitude", 
            "rainfall", "max_temperature", "min_temperature", 
            "temperature_range", "geom_wkt"
        ])

    def test_climate_dataset_verifier(self):
        """Verify ClimateDatasetVerifier logic for master and TN grid datasets."""
        from data_pipeline.validation.verification_engine import ClimateDatasetVerifier
        
        verifier = ClimateDatasetVerifier()
        
        # Create temp directory for synthetic files
        temp_dir = self.test_dir.name
        master_temp = os.path.join(temp_dir, "synthetic_master.csv")
        grid_temp = os.path.join(temp_dir, "synthetic_grid.csv")
        
        # 1. Test clean datasets
        clean_master = pd.DataFrame({
            "date": ["2022-01-01", "2022-01-02"],
            "latitude": [12.0, 15.5],
            "longitude": [78.5, 80.0],
            "rainfall": [0.0, 150.25],
            "max_temperature": [32.5, 34.0],
            "min_temperature": [22.0, 24.5]
        })
        clean_master.to_csv(master_temp, index=False)
        
        rep_master = verifier.verify_master_dataset(master_temp)
        self.assertEqual(rep_master["status"], "PASS")
        self.assertEqual(rep_master["health_score"], 100.0)
        self.assertEqual(rep_master["checks"]["coordinates"]["status"], "PASS")
        self.assertEqual(rep_master["checks"]["rainfall"]["status"], "PASS")
        
        clean_grid = pd.DataFrame({
            "grid_id": ["TN_GRID_000001", "TN_GRID_000001"],
            "date": ["2022-01-01", "2022-01-02"],
            "latitude": [10.0, 10.0],
            "longitude": [78.0, 78.0],
            "rainfall": [1.5, 0.0],
            "max_temperature": [35.0, 36.0],
            "min_temperature": [25.0, 26.0],
            "temperature_range": [10.0, 10.0],
            "geom_wkt": ["SRID=4326;POINT(78.0000 10.0000)", "SRID=4326;POINT(78.0000 10.0000)"]
        })
        clean_grid.to_csv(grid_temp, index=False)
        
        rep_grid = verifier.verify_tn_grid_dataset(grid_temp)
        self.assertEqual(rep_grid["status"], "PASS")
        self.assertEqual(rep_grid["health_score"], 100.0)
        self.assertEqual(rep_grid["checks"]["grid_id_integrity"]["status"], "PASS")
        self.assertEqual(rep_grid["checks"]["wkt_consistency"]["status"], "PASS")

        # 2. Test anomalous datasets (expecting FAIL status and low health scores)
        bad_master = pd.DataFrame({
            "date": ["2022/01/01", "2022-01-02", "2022-01-02"], # Bad date format + duplicate
            "latitude": [2.0, 15.5, 15.5],                      # Lat 2.0 is out of bounds for master
            "longitude": [78.5, 80.0, 80.0],
            "rainfall": [-10.0, 150.25, 150.25],                # Negative rain
            "max_temperature": [32.5, 20.0, 20.0],
            "min_temperature": [22.0, 25.0, 25.0]                # Max < Min
        })
        bad_master.to_csv(master_temp, index=False)
        
        rep_bad_master = verifier.verify_master_dataset(master_temp)
        self.assertEqual(rep_bad_master["status"], "FAIL")
        self.assertLess(rep_bad_master["health_score"], 100.0)
        self.assertEqual(rep_bad_master["checks"]["dates"]["status"], "FAIL")
        self.assertEqual(rep_bad_master["checks"]["coordinates"]["status"], "FAIL")
        self.assertEqual(rep_bad_master["checks"]["rainfall"]["status"], "FAIL")
        self.assertEqual(rep_bad_master["checks"]["temperatures"]["status"], "FAIL")
        self.assertEqual(rep_bad_master["checks"]["duplicates"]["status"], "FAIL")
        
        bad_grid = pd.DataFrame({
            "grid_id": ["TN_GRID_000001", "TN_GRID_000002"], # Inconsistent mapping (same coordinates for different IDs or same ID to diff coords)
            "date": ["2022-01-01", "2022-01-01"],
            "latitude": [10.0, 10.0],                        # Same lat/lon but duplicate records for date
            "longitude": [78.0, 78.0],
            "rainfall": [1.5, 0.0],
            "max_temperature": [35.0, 36.0],
            "min_temperature": [25.0, 26.0],
            "temperature_range": [8.0, 10.0],                # 35-25 = 10 (not 8)
            "geom_wkt": ["SRID=4326;POINT(10.0000 78.0000)", "SRID=4326;POINT(78.0000 10.0000)"] # Swapped coordinates in WKT (pointing to invalid coords)
        })
        bad_grid.to_csv(grid_temp, index=False)
        
        rep_bad_grid = verifier.verify_tn_grid_dataset(grid_temp)
        self.assertEqual(rep_bad_grid["status"], "FAIL")
        self.assertEqual(rep_bad_grid["checks"]["temperatures"]["status"], "FAIL")
        self.assertEqual(rep_bad_grid["checks"]["wkt_consistency"]["status"], "FAIL")
        self.assertEqual(rep_bad_grid["checks"]["duplicates"]["status"], "FAIL")

    def test_climate_etl_pipeline(self):
        """Verify the ClimateETLPipeline orchestration on mock datasets."""
        from data_pipeline.pipeline import ClimateETLPipeline
        import unittest.mock as mock
        
        # Create a mock config pointing to our temp directory for raw inputs
        temp_dir = self.test_dir.name
        
        # Create folders inside temp matching real project structure
        os.makedirs(os.path.join(temp_dir, "data/raw/rainfall"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "data/raw/max_temperature"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "data/raw/min_temperature"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "data/processed/intermediate"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "logs/geospatial_reports"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "logs/verification_reports"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "docs"), exist_ok=True)
        os.makedirs(os.path.join(temp_dir, "data_pipeline"), exist_ok=True)
        
        mock_config = {
            "paths": {
                "rainfall_dir": "data/raw/rainfall",
                "max_temp_dir": "data/raw/max_temperature",
                "min_temp_dir": "data/raw/min_temperature",
                "processed_dir": "data/processed",
                "master_output": "data/processed/climate_master.csv",
                "supported_formats": [".nc", ".grd"]
            },
            "logging": {
                "pipeline_log": "logs/pipeline.log",
                "analysis_log": "logs/analysis.log"
            },
            "validation": {
                "temperature": {"min": -20.0, "max": 55.0},
                "rainfall": {"min": 0.0, "max": 1000.0}
            }
        }
        
        with open(os.path.join(temp_dir, "data_pipeline/config.yaml"), "w", encoding="utf-8") as f:
            yaml.dump(mock_config, f)
        
        # Create a minimal Rainfall NetCDF file using xarray
        import xarray as xr
        
        times = pd.date_range("2022-01-01", periods=2)
        lats = [10.0, 12.0]
        lons = [78.0, 79.0]
        
        rain_data = np.random.uniform(0.0, 50.0, (2, 2, 2))
        ds_rain = xr.Dataset(
            data_vars=dict(
                RAINFALL=(["TIME", "LATITUDE", "LONGITUDE"], rain_data)
            ),
            coords=dict(
                TIME=times,
                LATITUDE=lats,
                LONGITUDE=lons
            )
        )
        nc_path = os.path.join(temp_dir, "data/raw/rainfall/sample_rain.nc")
        ds_rain.to_netcdf(nc_path)
        ds_rain.close()
        
        # Create max and min temp GRD files (2 days, 31x31 floats)
        max_temp_grd = np.random.uniform(25.0, 38.0, 2 * 31 * 31).astype(np.float32)
        max_grd_path = os.path.join(temp_dir, "data/raw/max_temperature/Maxtemp_MaxT_2022.GRD")
        max_temp_grd.tofile(max_grd_path)
        
        min_temp_grd = np.random.uniform(15.0, 24.0, 2 * 31 * 31).astype(np.float32)
        min_grd_path = os.path.join(temp_dir, "data/raw/min_temperature/Mintemp_MinT_2022.GRD")
        min_temp_grd.tofile(min_grd_path)
        
        # Now instantiate pipeline
        pipeline = ClimateETLPipeline()
        pipeline.config = mock_config
        
        # Patch dependencies to run on temp_dir
        with mock.patch("data_pipeline.pipeline.PROJECT_ROOT", temp_dir):
            with mock.patch("data_pipeline.transformation.run_standardization.PROJECT_ROOT", temp_dir):
                with mock.patch("data_pipeline.transformation.run_merging.PROJECT_ROOT", temp_dir):
                    with mock.patch("data_pipeline.geospatial.run_geospatial.PROJECT_ROOT", temp_dir):
                        with mock.patch("data_pipeline.validation.run_verification.PROJECT_ROOT", temp_dir):
                            with contextlib.redirect_stdout(io.StringIO()):
                                success = pipeline.run()
                            
                            self.assertTrue(success)
                            
                            master_out = os.path.join(temp_dir, "data/processed/climate_master.csv")
                            grid_out = os.path.join(temp_dir, "data/processed/tamil_nadu_climate_grid.csv")
                            
                            self.assertTrue(os.path.exists(master_out))
                            self.assertTrue(os.path.exists(grid_out))

if __name__ == "__main__":
    unittest.main()

import os
import sys
import yaml
import numpy as np
import xarray as xr

# Add root folder to sys.path to enable backend imports
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def test_step(description, condition_func):
    try:
        success, details = condition_func()
        if success:
            print(f"  [PASS] {description}")
            if details:
                print(f"    -> {details}")
            return True
        else:
            print(f"  [FAIL] {description}")
            if details:
                print(f"    -> ERROR: {details}")
            return False
    except Exception as e:
        print(f"  [FAIL] {description}")
        print(f"    -> CRASHED: {str(e)}")
        return False

def verify_all():
    print_header("Bharat Climate Twin AI - Phase 2A Acceptance Test Suite")
    
    results = []
    
    # 1. Folder structure exists
    def check_folders():
        required_dirs = [
            "data/raw/rainfall",
            "data/raw/max_temperature",
            "data/raw/min_temperature",
            "data/processed",
            "data/external",
            "data/imd",
            "data/insat",
            "logs"
        ]
        missing = []
        for d in required_dirs:
            full_path = os.path.join(PROJECT_ROOT, d)
            if not os.path.isdir(full_path):
                missing.append(d)
        if not missing:
            return True, f"All {len(required_dirs)} required directories are verified."
        return False, f"Missing directories: {', '.join(missing)}"
        
    results.append(test_step("Folder structure exists", check_folders))
    
    # 2. Dataset files detected
    def check_datasets():
        import glob
        rf_files = glob.glob(os.path.join(PROJECT_ROOT, "data/raw/rainfall/*.nc"))
        max_t_files = glob.glob(os.path.join(PROJECT_ROOT, "data/raw/max_temperature/*.GRD"))
        min_t_files = glob.glob(os.path.join(PROJECT_ROOT, "data/raw/min_temperature/*.GRD"))
        
        details = f"Rainfall: {len(rf_files)} (.nc), Max Temp: {len(max_t_files)} (.GRD), Min Temp: {len(min_t_files)} (.GRD) detected."
        if rf_files and max_t_files and min_t_files:
            return True, details
        return False, f"Missing datasets in one or more directories. {details}"
        
    results.append(test_step("Dataset files detected", check_datasets))
    
    # 3. NetCDF readable
    def check_netcdf_readable():
        import glob
        rf_files = glob.glob(os.path.join(PROJECT_ROOT, "data/raw/rainfall/*.nc"))
        if not rf_files:
            return False, "No NetCDF files found to test."
        test_file = rf_files[0]
        try:
            ds = xr.open_dataset(test_file)
            dims = dict(ds.dims)
            vars_list = list(ds.data_vars.keys())
            ds.close()
            return True, f"Successfully parsed {os.path.basename(test_file)}. Dims: {dims}, Variables: {vars_list}"
        except Exception as e:
            return False, str(e)
            
    results.append(test_step("NetCDF reader readable", check_netcdf_readable))
    
    # 4. GRD readable
    def check_grd_readable():
        import glob
        max_t_files = glob.glob(os.path.join(PROJECT_ROOT, "data/raw/max_temperature/*.GRD"))
        if not max_t_files:
            return False, "No GRD files found to test."
        test_file = max_t_files[0]
        try:
            data = np.fromfile(test_file, dtype=np.float32)
            num_elements = len(data)
            num_days = num_elements / (31 * 31)
            is_valid_grid = (num_elements % (31 * 31) == 0)
            if is_valid_grid:
                return True, f"Successfully read {os.path.basename(test_file)}. Grid elements: {num_elements} ({num_days:.1f} days of 31x31 grids)."
            return False, f"Invalid grid count: {num_elements} elements is not a multiple of 31x31."
        except Exception as e:
            return False, str(e)
            
    results.append(test_step("GRD reader readable", check_grd_readable))
    
    # 5. Configuration file exists
    def check_config():
        config_path = os.path.join(PROJECT_ROOT, "config.yaml")
        if not os.path.isfile(config_path):
            return False, "config.yaml not found at root directory."
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f)
            paths_section = cfg.get("paths", {})
            db_section = cfg.get("database", {})
            return True, f"Loaded config.yaml. Keys verified: paths={list(paths_section.keys())}, database={list(db_section.keys())}."
        except Exception as e:
            return False, f"Failed to parse yaml: {str(e)}"
            
    results.append(test_step("Configuration file exists", check_config))
    
    # 6. PostgreSQL configuration exists
    def check_postgres_config():
        try:
            # Attempt backend database modules import
            from backend.config.database import engine, DATABASE_URL
            from backend.config.settings import settings
            
            # Mask password in URL for display
            display_url = DATABASE_URL
            if "@" in display_url:
                prefix, host_part = display_url.split("@", 1)
                if ":" in prefix:
                    proto, user_pass = prefix.split("://", 1)
                    if ":" in user_pass:
                        user, _ = user_pass.split(":", 1)
                        display_url = f"{proto}://{user}:*****@{host_part}"
            
            return True, f"SQLAlchemy engine setup verified. Connection URI: '{display_url}'"
        except Exception as e:
            return False, f"Database configuration load failure: {str(e)}"
            
    results.append(test_step("PostgreSQL configuration exists", check_postgres_config))
    
    # 7. Logging initialized
    def check_logging():
        pipeline_log = os.path.join(PROJECT_ROOT, "logs/pipeline.log")
        analysis_log = os.path.join(PROJECT_ROOT, "logs/analysis.log")
        
        p_ok = os.path.isfile(pipeline_log)
        a_ok = os.path.isfile(analysis_log)
        
        details = f"pipeline.log exists: {p_ok}, analysis.log exists: {a_ok}."
        if p_ok and a_ok:
            return True, details
        return False, f"Logging files missing. {details}"
        
    results.append(test_step("Logging initialized", check_logging))
    
    # Summary report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 60)
    
    if passed == total:
        print("  [SUCCESS] PHASE 2A WORKSPACE IS READY FOR PRODUCTION PIPELINE ETL")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()

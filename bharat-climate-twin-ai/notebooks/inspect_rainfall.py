import os
import glob
import xarray as xr
import numpy as np

def inspect_rainfall():
    print("==================================================")
    print("  IMD Rainfall NetCDF Dataset Analyzer")
    print("==================================================")
    
    # Path setup
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    rainfall_dir = os.path.join(project_root, "data", "raw", "rainfall")
    
    nc_files = glob.glob(os.path.join(rainfall_dir, "*.nc"))
    if not nc_files:
        print(f"[-] No NetCDF (.nc) files found in {rainfall_dir}")
        return
        
    print(f"[+] Found {len(nc_files)} NetCDF file(s) in {rainfall_dir}")
    
    for nc_file in nc_files:
        print(f"\n--- Analyzing File: {os.path.basename(nc_file)} ---")
        try:
            ds = xr.open_dataset(nc_file)
            
            # Dimensions
            print("\n[+] Dimensions:")
            for dim, size in ds.dims.items():
                print(f"  - {dim}: {size}")
                
            # Coordinates
            print("\n[+] Coordinates:")
            for coord_name in ds.coords:
                coord = ds.coords[coord_name]
                print(f"  - {coord_name} (dtype: {coord.dtype}, shape: {coord.shape})")
                if len(coord) > 0:
                    print(f"    Values range: {coord.values.min()} to {coord.values.max()}")
                    
            # Variables
            print("\n[+] Variables:")
            for var_name in ds.data_vars:
                var = ds.data_vars[var_name]
                print(f"  - {var_name} (dtype: {var.dtype}, dims: {var.dims}, shape: {var.shape})")
                
                # Check for attributes
                if var.attrs:
                    print("    Attributes:")
                    for attr_name, attr_val in var.attrs.items():
                        print(f"      - {attr_name}: {attr_val}")
                        
            # CRS Detection
            print("\n[+] Coordinate Reference System (CRS) / Spatial Convention:")
            crs_found = False
            # Check global attributes
            for attr in ['Conventions', 'crs', 'spatial_ref', 'grid_mapping']:
                if attr in ds.attrs:
                    print(f"  - Global Attribute '{attr}': {ds.attrs[attr]}")
                    crs_found = True
            # Check variable attributes
            for var_name in ds.data_vars:
                var = ds.data_vars[var_name]
                if 'grid_mapping' in var.attrs:
                    grid_mapping_var = var.attrs['grid_mapping']
                    print(f"  - Grid Mapping Variable: {grid_mapping_var}")
                    if grid_mapping_var in ds.variables:
                        print(f"    Details: {ds.variables[grid_mapping_var].attrs}")
                    crs_found = True
            if not crs_found:
                print("  - No explicit CRS metadata. Standard CF-1.0 Conventions geographic coordinate system assumed (WGS84 / EPSG:4326).")
            else:
                print("  - CF-1.0 WGS84 Geographic Lat/Lon Coordinate System.")
                
            # Missing values detection
            print("\n[+] Missing Values & Statistics:")
            for var_name in ds.data_vars:
                var = ds.data_vars[var_name]
                val_array = var.values
                nan_count = np.isnan(val_array).sum()
                total_elements = val_array.size
                nan_pct = (nan_count / total_elements) * 100
                
                print(f"  - Variable '{var_name}':")
                print(f"    - Total grid cells across time: {total_elements}")
                print(f"    - Missing (NaN) values: {nan_count} ({nan_pct:.2f}%)")
                print(f"    - Valid values: {total_elements - nan_count} ({(100 - nan_pct):.2f}%)")
                
                if total_elements > nan_count:
                    print(f"    - Data stats (excluding NaN):")
                    print(f"      - Min: {np.nanmin(val_array)}")
                    print(f"      - Max: {np.nanmax(val_array)}")
                    print(f"      - Mean: {np.nanmean(val_array):.4f}")
                    
            # Dataset Summary
            print("\n[+] Dataset Summary:")
            print(ds)
            
            ds.close()
        except Exception as e:
            print(f"[-] Error inspecting file {nc_file}: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    inspect_rainfall()

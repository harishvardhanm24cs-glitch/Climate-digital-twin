import os
import glob
import numpy as np

def inspect_min_temperature():
    print("==================================================")
    print("  IMD Min Temperature GRD Dataset Analyzer")
    print("==================================================")
    
    # Path setup
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    min_temp_dir = os.path.join(project_root, "data", "raw", "min_temperature")
    
    grd_files = glob.glob(os.path.join(min_temp_dir, "*.GRD"))
    if not grd_files:
        print(f"[-] No GRD files found in {min_temp_dir}")
        return
        
    print(f"[+] Found {len(grd_files)} GRD file(s) in {min_temp_dir}")
    
    for grd_file in grd_files:
        filename = os.path.basename(grd_file)
        print(f"\n--- Analyzing File: {filename} ---")
        try:
            # Check file size
            file_size = os.path.getsize(grd_file)
            print(f"[+] File Size: {file_size} bytes ({file_size / (1024 * 1024):.2f} MB)")
            
            # Read binary flat array
            data = np.fromfile(grd_file, dtype=np.float32)
            total_elements = len(data)
            
            # Grid specifications
            rows = 31
            cols = 31
            elements_per_day = rows * cols
            num_days = total_elements // elements_per_day
            
            print(f"[+] Raster size: {rows} rows x {cols} columns")
            print(f"[+] Number of rows: {rows}")
            print(f"[+] Number of columns: {cols}")
            print(f"[+] Cell resolution: 1.0 degree x 1.0 degree")
            print(f"[+] Total days: {num_days} days (expected matching year length)")
            
            # Bounding box centers vs edges
            print("[+] Spatial Bounding Box:")
            print("    - Grid Centers: Latitude [7.5°N, 37.5°N], Longitude [67.5°E, 97.5°E]")
            print("    - Grid Boundaries: Latitude [7.0°N, 38.0°N], Longitude [67.0°E, 98.0°E]")
            print("[+] Coordinate Reference System: EPSG:4326 (WGS 84 Geographic)")
            
            # NoData Detection
            nodata_val = 99.9
            nodata_mask = data >= 99.0
            nodata_count = int(np.sum(nodata_mask))
            nodata_pct = (nodata_count / total_elements) * 100
            
            print(f"[+] NoData value: {nodata_val}")
            print(f"[+] NoData count: {nodata_count} of {total_elements} grid cells ({nodata_pct:.2f}%)")
            
            # Stats on valid data
            valid_data = data[~nodata_mask]
            print(f"[+] Valid data count: {len(valid_data)} grid cells ({100 - nodata_pct:.2f}%)")
            
            if len(valid_data) > 0:
                print(f"[+] Temperature Statistics (°C):")
                print(f"    - Min: {np.min(valid_data):.2f}")
                print(f"    - Max: {np.max(valid_data):.2f}")
                print(f"    - Mean: {np.mean(valid_data):.4f}")
            else:
                print("    - No valid data values found.")
                
            # Metadata summary
            print("[+] Metadata:")
            print(f"    - Data Format: IEEE 754 float32 (single precision)")
            print(f"    - Grid spacing: regular spacing, 1.0 degree")
            print(f"    - Layout: daily 31x31 float grids stored consecutively")
            
        except Exception as e:
            print(f"[-] Error inspecting file {grd_file}: {e}")

if __name__ == "__main__":
    inspect_min_temperature()

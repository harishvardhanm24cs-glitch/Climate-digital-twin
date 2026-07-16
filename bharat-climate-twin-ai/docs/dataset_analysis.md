# 🔬 Climate Dataset Scientific Analysis

This document provides a detailed scientific analysis of the raw weather datasets imported for the Bharat Climate Twin AI system.

## 1. High-Resolution Daily Rainfall (NetCDF)

### Dataset Description
High-resolution gridded daily rainfall dataset covering the Indian landmass, formatted as NetCDF4. It contains daily accumulations measured in millimeters (mm).

### Spatial & Temporal Specifications
- **Spatial Resolution**: 0.25° x 0.25° grid (~25 km resolution).
- **Spatial Boundaries**:
  - Latitude: 6.5° N to 38.5° N (129 grid points)
  - Longitude: 66.5° E to 100.0° E (135 grid points)
- **Temporal Resolution**: Daily intervals from 2022 to 2025.
- **Temporal Coverage**: 365 days per normal year (366 days for leap year 2024).

### Coordinate Reference System (CRS)
- **Specification**: Geographic coordinate system conforming to CF-1.0 Conventions, using the WGS 84 ellipsoid (EPSG:4326).
- **Variables**:
  - `RAINFALL` (TIME, LATITUDE, LONGITUDE): daily rainfall value (float32, mm).
  - `TIME` (TIME): daily date markers.
  - `LATITUDE` (LATITUDE): grid y-coordinates.
  - `LONGITUDE` (LONGITUDE): grid x-coordinates.

### Data Quality & Missing Values
- **Missing Value Sentinel**: NaNs are used for geographic regions outside the Indian political borders and territorial landmass (e.g. over oceans and surrounding countries).
- **Missing Rate**: ~71.49% of the full spatial-temporal bounding box contains NaN values, representing sea surfaces and neighboring regions.

### Preprocessing Requirements
1. **Spatial Interpolation**: The 0.25° resolution of the rainfall dataset must be aligned with the 1.0° resolution temperature datasets (either by up-sampling temperature or down-sampling rainfall using bilinear/nearest-neighbor interpolation).
2. **Clipping**: Clip datasets to a standardized bounding box `[6.0°N to 38.0°N]` and `[68.0°E to 98.0°E]` as defined in the pipeline specification.
3. **NaN Imputation**: Retain NaNs for water bodies and land clipping, or impute with 0.0 for near-boundary land points where appropriate.

---

## 2. Gridded Daily Temperatures (Binary GRD)

### Dataset Description
India Meteorological Department (IMD) daily gridded maximum and minimum temperature datasets, distributed as flat binary files. They record the daily extreme values in degrees Celsius (°C).

### Spatial & Temporal Specifications
- **Spatial Resolution**: 1.0° x 1.0° grid (~100 km resolution).
- **Spatial Boundaries**:
  - Latitude: 7.5° N to 37.5° N (31 grid points)
  - Longitude: 67.5° E to 97.5° E (31 grid points)
- **Temporal Resolution**: Daily intervals from 2021 to 2025.

### Coordinate Reference System (CRS)
- **Specification**: Geographic coordinate system (EPSG:4326 / WGS 84), with cells arranged in a regular grid where spacing is exactly 1.0 degree.
- **Variables**: Implicit `max_temperature` and `min_temperature` based on the file name. The files contain contiguous float32 values of shape `(days, 31, 31)`.

### Data Quality & Missing Values
- **Missing Value Sentinel**: A floating-point value of `99.9` is used to represent missing values or points outside the Indian landmass.
- **Missing Rate**: ~60.35% of grid points contain the `99.9` sentinel value, indicating cells over the ocean or neighboring territories.

### Preprocessing Requirements
1. **Sentinel Masking**: Replace `99.9` values with `numpy.nan` or a masked array to prevent skewing statistical calculations or model weights.
2. **Spatial Resampling**: Resample from 1.0° to 0.25° to match the high-resolution rainfall grid using bilinear interpolation.
3. **Temporal Alignment**: Shift daily indices to coordinate date indices, and match leap year days (366 days in 2024) to the Gregorian calendar.

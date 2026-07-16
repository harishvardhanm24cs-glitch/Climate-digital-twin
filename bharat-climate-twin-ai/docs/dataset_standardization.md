# 🔬 Climate Dataset Standardization Specification

This document details the standardization processes implemented in Phase 2A - Step 4.1 to align raw India Meteorological Department (IMD) gridded datasets into a common tabular representation.

---

## 📋 Target Tabular Structure

All validated datasets are processed, flattened, and exported into regular tabular CSV representations before any merge pipelines are invoked. The target database tables and analytical engines expect files to possess the following column configurations:

| Column Name | Data Type | Units | Description |
|---|---|---|---|
| `date` | String | None | ISO-8601 formatted date (e.g. `YYYY-MM-DD`) |
| `latitude` | Float | Degrees North | Grid center coordinate, rounded to 4 decimals |
| `longitude` | Float | Degrees East | Grid center coordinate, rounded to 4 decimals |
| `rainfall` | Float | mm | Daily rainfall accumulation (Rainfall files only) |
| `max_temperature` | Float | °C | Daily maximum temperature (Max Temperature files only) |
| `min_temperature` | Float | °C | Daily minimum temperature (Min Temperature files only) |

---

## 🛠️ Standardization Specifications

### 1. Date Format Alignment
*   **NetCDF**: Time dimensions are extracted from NetCDF datetime arrays (stored as nanosecond-precision arrays). These are formatted to ISO-8601 string representations: `YYYY-MM-DD`.
*   **GRD Binary**: Implicit dates are mapped by generating calendar ranges starting from January 1st of the year extracted from the file name. The day increments are aligned with leap-year structures (e.g. 366 days in 2024). These are formatted to standard ISO-8601 dates: `YYYY-MM-DD`.

### 2. Coordinate Precision
*   Grid coordinate dimensions (Latitudes, Longitudes) are cast to float and rounded to exactly **4 decimal places** (e.g., `26.2500` or `7.5000`) using `numpy.round()`. This enforces strict coordinate hashing downstream for spatial joins.

### 3. Missing Value Representation
*   **Rainfall**: Cells containing `NaN` representing ocean bodies or regions outside the political boundaries of India are represented as empty cells in the output CSV (standard pandas empty string `na_rep=""`).
*   **Temperature**: The sentinel value of `99.9` representing out-of-bounds or missing gridded points is detected and replaced with Python `numpy.nan`, which is saved as an empty cell in the output CSV.

### 4. Numeric Precision
*   Climate variables values (rainfall, max temperature, and min temperature) are rounded to exactly **2 decimal places** (e.g., `24.57` or `0.00`).

---

## 📂 Processed Intermediate Outputs

Standardized intermediate files are stored in `data/processed/intermediate/` as:

1.  `rainfall_standardized.csv` (tabular compilation of all years: 2022 - 2025)
2.  `max_temperature_standardized.csv` (tabular compilation of all years: 2021 - 2025)
3.  `min_temperature_standardized.csv` (tabular compilation of all years: 2021 - 2025)

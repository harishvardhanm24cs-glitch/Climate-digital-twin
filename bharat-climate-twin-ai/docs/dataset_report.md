# Bharat Climate Twin AI — Dataset Quality Assessment Report

> [!NOTE]
> This report is automatically compiled by the `DatasetAssessor` telemetry module.
> It audits data schemas, date structures, coordinates, and null percentages.

## 1. Executive Summary Table

| Dataset File | Total Records | Duplicates | Temporal Resolution | Spatial Resolution | Null Value Rate |
|---|---|---|---|---|---|
| imd_rainfall.csv | 31 | 0 | Daily | 3 Regions | rainfall: 9.68% |
| imd_max_temp.csv | 30 | 0 | Daily | 3 Regions | 0.0% (Clean) |
| imd_min_temp.csv | 30 | 0 | Daily | 3 Regions | 0.0% (Clean) |

---

## 2. Detailed Diagnostics

### 📊 Dataset: `imd_rainfall.csv`

*   **File Path**: `d:/Climate digital twin/bharat-climate-twin-ai\data/raw\imd_rainfall.csv`
*   **Total Records Count**: 31
*   **Duplicate Rows Count**: 0
*   **Temporal Focus**:
    *   *Date Column*: `date`
    *   *Inferred Format*: `YYYY-MM-DD`
    *   *Time Span*: `2026-06-01` to `2026-06-10`
    *   *Resolution*: Daily
*   **Spatial Focus**:
    *   *Coordinate Type*: Regional partitions
    *   *Region Field*: `region`
    *   *Represented Zones*: Himalayas, Deccan, Ganges_Plains

**Schema & Datatypes**:

| Column Name | Inferred Datatype | Null Count | Null Percentage |
|---|---|---|---|
| `date` | `str` | 0 | 0.0% |
| `region` | `str` | 0 | 0.0% |
| `rainfall` | `float64` | 3 | 9.68% |


### 📊 Dataset: `imd_max_temp.csv`

*   **File Path**: `d:/Climate digital twin/bharat-climate-twin-ai\data/raw\imd_max_temp.csv`
*   **Total Records Count**: 30
*   **Duplicate Rows Count**: 0
*   **Temporal Focus**:
    *   *Date Column*: `date`
    *   *Inferred Format*: `YYYY-MM-DD`
    *   *Time Span*: `2026-06-01` to `2026-06-10`
    *   *Resolution*: Daily
*   **Spatial Focus**:
    *   *Coordinate Type*: Regional partitions
    *   *Region Field*: `region`
    *   *Represented Zones*: Himalayas, Deccan, Ganges_Plains

**Schema & Datatypes**:

| Column Name | Inferred Datatype | Null Count | Null Percentage |
|---|---|---|---|
| `date` | `str` | 0 | 0.0% |
| `region` | `str` | 0 | 0.0% |
| `max_temp` | `float64` | 0 | 0.0% |


### 📊 Dataset: `imd_min_temp.csv`

*   **File Path**: `d:/Climate digital twin/bharat-climate-twin-ai\data/raw\imd_min_temp.csv`
*   **Total Records Count**: 30
*   **Duplicate Rows Count**: 0
*   **Temporal Focus**:
    *   *Date Column*: `date`
    *   *Inferred Format*: `YYYY-MM-DD`
    *   *Time Span*: `2026-06-01` to `2026-06-10`
    *   *Resolution*: Daily
*   **Spatial Focus**:
    *   *Coordinate Type*: Regional partitions
    *   *Region Field*: `region`
    *   *Represented Zones*: Himalayas, Deccan, Ganges_Plains

**Schema & Datatypes**:

| Column Name | Inferred Datatype | Null Count | Null Percentage |
|---|---|---|---|
| `date` | `str` | 0 | 0.0% |
| `region` | `str` | 0 | 0.0% |
| `min_temp` | `float64` | 0 | 0.0% |


---

## 3. Data Quality Issues & Cleaning Strategy

> [!WARNING]
> We identified critical null parameters and duplicate entries in the raw rainfall records.

### Recommended Cleaning Steps:
1.  **Duplicate Pruning**: Group by `(region, date)` index and compute the mean of telemetry observations to eliminate spatial coordinate collisions.
2.  **Date Standardisation**: Enforce ISO-8601 string conversions (`YYYY-MM-DD`) on the date field to standardise timeline alignment.
3.  **Null Evaporation/Evapotranspiration**: Perform regional linear interpolation along sorted chronological subsets to fill missing coordinates without introducing discontinuities.

## 4. Climate Data Observations

*   **Thermal Ranges**: High summer maxima detected across the Deccan region (+38°C to +45°C), stressing local risk engines.
*   **Monsoon Inundation**: Rapid rainfall spikes (up to 50 mm/day) show high variability, requiring robust moving average filters to capture seasonal progression curves.

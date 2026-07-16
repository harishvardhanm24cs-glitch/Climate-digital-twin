# Climate Dataset Verification Report

> [!NOTE]
> **Overall Status**: 🟢 PASS
> **Timestamp**: 2026-06-25T18:07:43.646169Z
> All critical data integrity, coordinates bounds, physical ranges, and spatial mapping tests have passed.

## 1. Executive Summary Table

| Dataset File | Total Records | Health Score | Status |
| :--- | :--- | :--- | :--- |
| `climate_master.csv` | 25,794,080 | 100.0000% | 🟢 PASS |
| `tamil_nadu_climate_grid.csv` | 580,011 | 100.0000% | 🟢 PASS |

---

## 2. Diagnostics: `climate_master.csv`

*   **File Path**: `D:/Climate digital twin/bharat-climate-twin-ai/data/processed/climate_master.csv`
*   **Total Records**: 25,794,080
*   **Health Score**: **100.0000%**

### Individual Checks Status
| Check Category | Status | Details |
| :--- | :--- | :--- |
| **Missing Values** | 🟢 PASS | Critical missing in date/lat/lon: False |
| **Duplicates** | 🟢 PASS | Found 0 duplicate coordinate-date records. |
| **Coordinates** | 🟢 PASS | Coordinates outside India bounding box: 0 records. |
| **Rainfall** | 🟢 PASS | Negative rainfall: 0 rows. Extreme values (>2000mm): 0 rows. |
| **Temperatures** | 🟢 PASS | Out of physical range: 0 rows. Max temp < Min temp: 0 rows. |
| **Dates** | 🟢 PASS | Invalid date formats or values: 0 rows. |

**Missing Values Break-down**:
| Column | Null Count | Null Percentage |
| :--- | :--- | :--- |
| `date` | 0 | 0.0000% |
| `latitude` | 0 | 0.0000% |
| `longitude` | 0 | 0.0000% |
| `rainfall` | 18,541,755 | 71.8838% |
| `max_temperature` | 25,146,283 | 97.4886% |
| `min_temperature` | 25,146,200 | 97.4883% |

---

## 3. Diagnostics: `tamil_nadu_climate_grid.csv`

*   **File Path**: `D:/Climate digital twin/bharat-climate-twin-ai/data/processed/tamil_nadu_climate_grid.csv`
*   **Total Records**: 580,011
*   **Health Score**: **100.0000%**

### Individual Checks Status
| Check Category | Status | Details |
| :--- | :--- | :--- |
| **Missing Values** | 🟢 PASS | Critical missing fields: False |
| **Duplicates** | 🟢 PASS | Duplicate coordinates-date: 0. Duplicate grid_id-date: 0. |
| **Coordinates** | 🟢 PASS | Coordinates outside Tamil Nadu bounding box: 0 records. |
| **Rainfall** | 🟢 PASS | Negative rainfall: 0 rows. Extreme values (>2000mm): 0 rows. |
| **Temperatures** | 🟢 PASS | OOB: 0, Max < Min: 0, Range error: 0. |
| **Grid Id Integrity** | 🟢 PASS | Format errors: 0. Inconsistent spatial mapping IDs: 0. |
| **Dates** | 🟢 PASS | Invalid date formats or values: 0 rows. |
| **Wkt Consistency** | 🟢 PASS | WKT Format errors: 0. Coordinate alignments: 0. |

**Missing Values Break-down**:
| Column | Null Count | Null Percentage |
| :--- | :--- | :--- |
| `grid_id` | 0 | 0.0000% |
| `date` | 0 | 0.0000% |
| `latitude` | 0 | 0.0000% |
| `longitude` | 0 | 0.0000% |
| `rainfall` | 160,704 | 27.7071% |
| `max_temperature` | 538,013 | 92.7591% |
| `min_temperature` | 538,013 | 92.7591% |
| `temperature_range` | 538,013 | 92.7591% |
| `geom_wkt` | 0 | 0.0000% |


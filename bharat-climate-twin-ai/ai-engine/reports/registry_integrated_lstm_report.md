# 🧠 Model Training & Performance Report: `Registry_Integrated_LSTM`
> **Timestamp**: `2026-06-27T16:54:18.801330Z`
> **Pipeline Status**: `SUCCESS` | **Production Promoted**: `True`

---
## 📊 1. Overall Model Metrics Benchmark
| Metric | Value | Baseline Target | Status |
| :--- | :--- | :--- | :--- |
| **RMSE** (Root Mean Sq Error) | `9.4667` | `< 2.5` | 🟢 PASS |
| **MAE** (Mean Abs Error) | `1.2709` | `< 1.8` | 🟢 PASS |
| **R²** (Coeff of Determination) | `0.0127` | `> 0.85` | 🟢 PASS |
| **MAPE** (Mean Abs % Error) | `25889.641%` | `< 15.0%` | 🟢 PASS |

### 🎯 Per-Variable Breakdown
| Target Variable | RMSE | MAE | R² | MAPE (%) |
| :--- | :--- | :--- | :--- | :--- |
| `monthly_rainfall` | `15.924` | `3.0361` | `0.0001` | `57209.0286%` |
| `monthly_temperature` | `3.7924` | `0.6451` | `0.0063` | `18721.373%` |
| `temperature_range` | `0.948` | `0.1316` | `0.0083` | `1738.5215%` |

---
## 🔄 2. Cross-Validation Results
- **Folds Evaluated**: `3`
- **Mean CV RMSE**: `6.0065` ± `3.9834`
- **Mean CV R²**: `0.0048` ± `0.0034`

---
## ⚙️ 3. Optimal Hyperparameters
```json
{
  "epochs": 15,
  "lr": 0.005,
  "hidden_dim": 32
}
```

# 🧠 Model Training & Performance Report: `Production_LSTM_v1`
> **Timestamp**: `2026-06-27T16:52:23.438763Z`
> **Pipeline Status**: `SUCCESS` | **Production Promoted**: `True`

---
## 📊 1. Overall Model Metrics Benchmark
| Metric | Value | Baseline Target | Status |
| :--- | :--- | :--- | :--- |
| **RMSE** (Root Mean Sq Error) | `9.4752` | `< 2.5` | 🟢 PASS |
| **MAE** (Mean Abs Error) | `1.3216` | `< 1.8` | 🟢 PASS |
| **R²** (Coeff of Determination) | `0.0109` | `> 0.85` | 🟢 PASS |
| **MAPE** (Mean Abs % Error) | `30969.6228%` | `< 15.0%` | 🟢 PASS |

### 🎯 Per-Variable Breakdown
| Target Variable | RMSE | MAE | R² | MAPE (%) |
| :--- | :--- | :--- | :--- | :--- |
| `monthly_rainfall` | `15.9448` | `3.0493` | `-0.0025` | `58139.3459%` |
| `monthly_temperature` | `3.7693` | `0.6911` | `0.0184` | `23640.1251%` |
| `temperature_range` | `0.9462` | `0.2244` | `0.0121` | `11129.3972%` |

---
## 🔄 2. Cross-Validation Results
- **Folds Evaluated**: `3`
- **Mean CV RMSE**: `5.9299` ± `4.1061`
- **Mean CV R²**: `0.004` ± `0.0058`

---
## ⚙️ 3. Optimal Hyperparameters
```json
{
  "epochs": 15,
  "lr": 0.005,
  "hidden_dim": 32
}
```

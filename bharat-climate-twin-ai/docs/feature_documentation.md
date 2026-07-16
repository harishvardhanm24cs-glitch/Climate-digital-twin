# Bharat Climate Twin AI - Climate Feature Engineering Documentation

This document provides a comprehensive catalogue and mathematical specification of the derived climate features engineered in **Phase 2A - Step 5**. These features enrich the core IMD meteorology observations to support downscaling models, scenario simulations, and risk assessment engines within the Digital Twin.

---

## 1. Overview

The Climate Feature Engineering stage takes the integrated spatial-temporal master climate records (`climate_master.csv`) and generates indicators that capture:
* **Microclimate variations**: Daily Temperature Range (DTR).
* **Short-term memory and momentum**: 7-day rolling moving averages.
* **Seasonal trends**: 30-day rolling moving averages and monthly totals.
* **Climatological extremes**: Climate Anomaly Score (Z-scores), Heatwave Indicator, and Drought Indicator.

These features are outputted to [climate_features.csv](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data/processed/climate_features.csv) and diagnostic metrics are saved to [feature_report.json](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/logs/feature_reports/feature_report.json).

---

## 2. Feature Catalogue

| Feature Name | Column ID | Type | Unit | Formula / Logic | Target ML / Core Utility |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Daily Temperature Range** | `temp_range` | Continuous | °C | $T_{\text{max}} - T_{\text{min}}$ | Crop yield stress, local microclimate volatility, diurnal energy fluxes. |
| **7-Day Rolling Rainfall** | `rainfall_roll_avg_7d` | Continuous | mm | 7-day backward rolling average | Short-term soil moisture replenishment, flash flood warning inputs. |
| **30-Day Rolling Rainfall** | `rainfall_roll_avg_30d` | Continuous | mm | 30-day backward rolling average | Hydrological dry spell indicators, groundwater recharging models. |
| **7-Day Rolling Temperature** | `temp_roll_avg_7d` | Continuous | °C | 7-day rolling average of daily mean temperature | Cumulative warmth index, vegetation stress index. |
| **30-Day Rolling Temperature** | `temp_roll_avg_30d` | Continuous | °C | 30-day rolling average of daily mean temperature | Decadal macroclimate shifts, ecological habitat suitability checks. |
| **Monthly Rainfall Total** | `monthly_rainfall_total` | Continuous | mm | Monthly sum per coordinate location | Monsoonal trend mapping, reservoir management simulations. |
| **Monthly Average Temp** | `monthly_temp_avg` | Continuous | °C | Monthly mean temperature per location | Climate change trend attribution, seasonal anomaly analysis. |
| **Climate Anomaly Score** | `climate_anomaly_score` | Continuous | Dimensionless | $|Z_{T_{\text{max}}}| + |Z_R|$ | Detection of compound climate extremes, environmental anomaly logging. |
| **Heatwave Indicator** | `heatwave_indicator` | Binary (0/1) | Boolean Flag | Regional thresholds (Hills vs. Plains) | Civil protection triggers, heat stress risk modelling, energy load sizing. |
| **Drought Indicator** | `drought_indicator` | Binary (0/1) | Boolean Flag | `rainfall_roll_avg_30d < 10.0 mm` | Agricultural crop failure risk, hydrological famine prevention warning. |

---

## 3. Mathematical Specifications

### A. Daily Temperature Range (DTR)
DTR measures the thermal variation occurring during a single 24-hour cycle. 
$$DTR_i = T_{\text{max}, i} - T_{\text{min}, i}$$
*Constraint:* If $DTR_i < 0$ due to raw reporting or sensor errors, the value is standardized by taking its absolute value, and an entry is logged.

### B. Rolling Averages (7-day and 30-day)
Calculated per spatial coordinate group $(latitude, longitude)$ ordered chronologically. A backward-looking sliding window with minimum periods of 1 is applied:
$$\overline{X}_{t, w} = \frac{1}{\min(t, w)} \sum_{k=0}^{\min(t, w)-1} X_{t-k}$$
Where:
* $X_t$ is the parameter value (Rainfall or Mean Temperature) at day $t$.
* $w \in \{7, 30\}$ is the window size in days.

### C. Monthly Aggregates
Computed dynamically for each calendar month and mapped back to all corresponding daily rows:
* **Monthly Rainfall Total**:
  $$\text{Total Rainfall}_{m, c} = \sum_{d \in m} R_{d, c}$$
* **Monthly Average Temperature**:
  $$\text{Average Temperature}_{m, c} = \frac{1}{N_m} \sum_{d \in m} T_{\text{mean}, d, c}$$
Where $m$ represents the month, $c$ represents the grid coordinate, and $N_m$ is the number of reporting days in that month.

### D. Climate Anomaly Score
Quantifies how extreme a day's weather is relative to the historical baseline of its spatial division:
$$\text{Climate Anomaly Score} = \left| \frac{T_{\text{max}} - \mu_{T_{\text{max}}, c}}{\sigma_{T_{\text{max}}, c}} \right| + \left| \frac{R - \mu_{R, c}}{\sigma_{R, c}} \right|$$
Where:
* $\mu$ and $\sigma$ are the historical mean and standard deviation of maximum temperature ($T_{\text{max}}$) and rainfall ($R$) calculated for the spatial coordinate $c$.
* If $\sigma < 10^{-6}$ (e.g. static climate or isolated observation), the Z-score contribution for that parameter defaults to $0.0$ to prevent numerical overflow.

### E. Heatwave Indicator
We model regional climatic thresholds based on IMD heatwave definitions:
* **Himalayas (Hills)**: Active if $T_{\text{max}} \ge 30^\circ\text{C}$.
* **Deccan & Ganges Plains (Plains)**: Active if $T_{\text{max}} \ge 40^\circ\text{C}$.
$$\text{heatwave\_indicator}_i = \begin{cases} 
1 & \text{if } (Region_i = \text{"Himalayas"} \land T_{\text{max}, i} \ge 30.0) \lor (Region_i \ne \text{"Himalayas"} \land T_{\text{max}, i} \ge 40.0) \\
0 & \text{otherwise}
\end{cases}$$

### F. Drought Indicator
A hydrological drought proxy triggers when the 30-day rolling rainfall average drops below a critical crop survivability threshold:
$$\text{drought\_indicator}_i = \begin{cases}
1 & \text{if } \text{rainfall\_roll\_avg\_30d}_i < 10.0\text{ mm} \\
0 & \text{otherwise}
\end{cases}$$

---

## 4. Pipeline Execution & Architecture

```mermaid
graph TD
    A[(climate_master.csv)] --> B[ClimateFeatureEngine]
    B --> C[Compute Daily Temp Range]
    C --> D[Compute Rolling Moving Averages]
    D --> E[Compute Monthly Aggregates]
    E --> F[Calculate Standardized Z-Scores]
    F --> G[Evaluate Heatwave & Drought Indicators]
    G --> H[(climate_features.csv)]
    G --> I[feature_report.json]
```

### Module File References
* **Engine Core**: [engine.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data_pipeline/feature_engineering/engine.py)
* **Execution Runner**: [run_features.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data_pipeline/feature_engineering/run_features.py)
* **Output Path**: [climate_features.csv](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data_pipeline/processed/climate_features.csv)
* **Report Path**: [feature_report.json](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/logs/feature_reports/feature_report.json)

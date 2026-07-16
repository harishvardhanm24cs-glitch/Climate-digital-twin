# 🌡️ Bharat Climate Twin AI — Climate Twin Core

The `climate-twin-core` service implements the analytical and physical equations governing climate dynamics. Unlike the statistical AI models, the Core relies on thermodynamic and oceanographic physical constraints to simulate climate trajectory updates.

---

## 📂 Directory Layout

The core modules are organized logically:

```
climate-twin-core/
├── simulation/           # Numerical solver models (thermodynamics, glacial runoff, SLR models)
├── state-engine/         # Manages the unified digital twin state machine over time steps
├── scenario-analysis/    # Shared Socioeconomic Pathways (SSP) scenario formulas
└── risk-engine/          # Heat indices (Wet-Bulb Temperature), agricultural stress indices
```

---

## 🔬 Core Mechanics

### 1. Physical Simulation Engine
Implements climate feedback math:
*   **Glacial Runoff**: Models runoffs in the Ganges/Brahmaputra basins as a function of temperature anomaly and ice sheet albedo.
*   **Sea Level Rise**: Combines thermal expansion coefficients with volume inputs from ice melt.
*   **Monsoon Thermodynamics**: Estimates moisture recycling loops and evapotranspiration indices across peninsular India.

### 2. Risk Engine & Telemetry Indexes
Translates physical weather numbers into threat alerts:
*   **Wet-Bulb Temperature (WBT)**: Combines relative humidity and temperature grids to monitor human survival thresholds (35°C limit).
*   **Standardized Precipitation Index (SPI)**: Measures meteorological drought deviation on weekly and monthly intervals.
*   **Coastal Inundation Risk (CIR)**: Evaluates low-lying coastal exposure under compound high-tide/sea-level surges (Mumbai, Sundarbans).

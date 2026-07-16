# Module 3 API Reference: Climate Analysis Engine

This document documents the main Python classes, method signatures, inputs, and outputs of the Climate Analysis Engine.

## `ClimateAnalysisEngine`
Core diagnostics runner class.

### `__init__(self, query_engine: TwinQueryEngine)`
* **Inputs**: Instantiated Module 2 `TwinQueryEngine` mediator.

### `run_full_analysis(self) -> Dict[str, Any]`
Runs all calculations and saves diagnostics to JSON.
* **Returns**: Report summary dictionary:
  ```json
  {
    "status": "SUCCESS",
    "timestamp": "2026-06-28T01:37:24Z",
    "diagnostics": {
      "avg_max_temp": 35.1,
      "total_rain": 83.9,
      "peak_temp": 38.5,
      "risk_variance": 0.81
    }
  }
  ```

---

## `ClimateStatisticsCalculator`
Descriptive stats processor.

### `calculate_mean(values: List[float]) -> float`
### `calculate_median(values: List[float]) -> float`
### `calculate_max(values: List[float]) -> float`
### `calculate_min(values: List[float]) -> float`
### `calculate_variance(values: List[float]) -> float`
### `calculate_std_dev(values: List[float]) -> float`
### `compute_summary(values: List[float]) -> Dict[str, float]`
* **Returns**: Dict containing all descriptive statistics.

---

## `TrendAnalyzer`
Linear regression calculations.

### `calculate_linear_regression(x: List[float], y: List[float]) -> Tuple[float, float]`
* **Returns**: `(slope, intercept)`.

### `analyze_sequence_trend(values: List[float]) -> Dict[str, Any]`
* **Returns**: Trend metadata including gradient and direction status (`INCREASING`, `DECREASING`, or `STABLE`).

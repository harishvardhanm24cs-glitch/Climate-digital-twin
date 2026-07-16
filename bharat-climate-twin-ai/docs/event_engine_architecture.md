# Climate Event Engine Architecture (Phase 2B.6)

The Climate Event Engine automatically scans grid cell state snapshots to identify climate anomalies (Heavy Rainfall, Heatwave, Drought, Flood Risk), compiles detailed alerts with severity and confidence scores, and archives them to historical logs.

```mermaid
graph TD
    subgraph Active Twin
        SM[StateManager]
        AS[Active States]
        SM --> AS
    end

    subgraph Climate Event Engine
        EE[ClimateEventEngine]
        DR[Detection Rules]
        SC[Severity & Confidence Calculator]
        EE --> DR
        DR --> SC
    end

    subgraph Storage Archives
        EH[(state_history/events)]
        EE --> EH
    end

    AS --> EE
```

---

## Anomaly Detection Rules

The engine processes snapshots using 4 pre-defined anomaly rules:

### 1. Heavy Rainfall
- **Trigger**: Rainfall $\ge 100.0\text{ mm}$ in a single day.
- **Severity**:
  - `CRITICAL` if rainfall $\ge 150.0\text{ mm}$.
  - `WARNING` otherwise.
- **Confidence Model**: Scales on intensity:
  $$\text{Confidence} = \max\left(0.0, \min\left(1.0, 0.75 + \frac{\text{Rainfall} - 100.0}{200.0}\right)\right)$$

### 2. Heatwave
- **Trigger**: Maximum temperature $\ge 40.0^\circ\text{C}$.
- **Severity**:
  - `CRITICAL` if max temperature $\ge 45.0^\circ\text{C}$.
  - `WARNING` otherwise.
- **Confidence Model**: Scales on margin above threshold:
  $$\text{Confidence} = \max\left(0.0, \min\left(1.0, 0.8 + \frac{\text{Temp} - 40.0}{25.0}\right)\right)$$

### 3. Drought
- **Trigger**: Rainfall $< 5.0\text{ mm}$ AND risk score $\ge 2.0$ (prolonged dry spell indicator).
- **Severity**:
  - `CRITICAL` if rainfall $< 1.0\text{ mm}$ AND risk score $\ge 4.0$.
  - `WARNING` otherwise.
- **Confidence Model**: Scales on risk correlation:
  $$\text{Confidence} = \max\left(0.0, \min\left(1.0, 0.65 + 0.06 \times \text{Risk}\right)\right)$$

### 4. Flood Risk
- **Trigger**: Rainfall $\ge 120.0\text{ mm}$ OR (rainfall $\ge 100.0\text{ mm}$ AND risk score $\ge 3.0$) (flood hazard conditions).
- **Severity**:
  - `CRITICAL` if rainfall $\ge 150.0\text{ mm}$ OR (rainfall $\ge 100.0\text{ mm}$ AND risk score $\ge 4.0$).
  - `WARNING` otherwise.
- **Confidence Model**: Scales on risk correlation:
  $$\text{Confidence} = \max\left(0.0, \min\left(1.0, 0.7 + 0.05 \times \text{Risk}\right)\right)$$

---

## Log Layout

Every event detection run creates a JSON file under `state_history/events/` named `events_<date_str>.json`. The format is:
```json
{
    "date": "2026-06-25",
    "detection_time": "2026-06-25T18:47:40Z",
    "total_events": 2,
    "events": [
        {
            "event_id": "f516a5d4-ba5e-4c22-b5e1-0c58e0a786ea",
            "grid_id": "GRID_03",
            "event_type": "heavy_rainfall",
            "date": "2026-06-25",
            "severity": "CRITICAL",
            "confidence": 1.0,
            "description": "Heavy rainfall of 160.0 mm detected.",
            "metrics": {
                "rainfall": 160.0,
                "risk_score": 2.5
            },
            "status": "ACTIVE"
        },
        {
            "event_id": "8b51fe44-be1f-4bb2-b5e1-0c58e0a786ea",
            "grid_id": "GRID_03",
            "event_type": "flood_risk",
            "date": "2026-06-25",
            "severity": "CRITICAL",
            "confidence": 0.825,
            "description": "Elevated flood risk detected due to heavy rainfall (160.0 mm) and risk score (2.5).",
            "metrics": {
                "rainfall": 160.0,
                "risk_score": 2.5
            },
            "status": "ACTIVE"
        }
    ]
}
```
Use `get_event_history()` to read and compile past logs.

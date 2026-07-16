# Scenario Simulation Engine Architecture (Phase 2B.5)

The Scenario Simulation Engine executes "What-If" sandbox climate scenario simulations on the Digital Twin's active states without permanently mutating the main manager state.

```mermaid
graph TD
    subgraph Active State
        SM[StateManager]
        AS[Active States]
        SM --> AS
    end

    subgraph Simulation Execution Sandbox
        SE[ScenarioSimulationEngine]
        RM[Rule Modifiers]
        RR[Risk & Status Recompute]
        SE --> RM
        RM --> RR
    end

    subgraph Output Files
        SR[simulation_result.json]
        SH[(state_history/simulations)]
        SE --> SR
        SE --> SH
    end

    AS --> SE
```

---

## Scenario Modifiers & Rules

The simulation engine supports 5 pre-defined sandbox scenarios:

### 1. Temperature Increase
- **Rules**: Adds a positive offset $\Delta T$ to `max_temperature` and `min_temperature` for all grid cells.
- **Risk score impact**: Adds $+0.2$ to the risk score per $1.0^\circ\text{C}$ rise.
- **Status impact**: Re-evaluates status (transitions to `WARNING` if temp $\ge 40.0^\circ\text{C}$, or `CRITICAL` if temp $\ge 45.0^\circ\text{C}$).

### 2. Rainfall Increase
- **Rules**: Scales current rainfall by a positive percentage parameter $P$ (i.e. $Rain_{\text{sim}} = Rain_{\text{orig}} \times (1.0 + P / 100.0)$).
- **Risk score impact**: Adds $+1.5$ to risk score if rainfall exceeds $150.0\text{ mm}$ (flood risk).

### 3. Rainfall Decrease
- **Rules**: Scales rainfall down by a percentage $P$, keeping a minimum floor of $0.0\text{ mm}$.
- **Risk score impact**: Adds $+1.0$ to risk score if rainfall drops below $5.0\text{ mm}$ (drought risk).

### 4. Heatwave
- **Rules**: Increases `max_temperature` by $\Delta T$ (default offset is $+5.0^\circ\text{C}$) and sets the heatwave indicator. Nighttime minimum temperatures also rise by $\Delta T \times 0.6$.
- **Risk score impact**: Adds $+1.5$ penalty to risk score.

### 5. Drought
- **Rules**: Forces rainfall to $0.0\text{ mm}$ and sets the drought indicator.
- **Risk score impact**: Adds $+2.0$ penalty to risk score.

---

## Risk Score Clamping & Status Re-evaluation
After executing modifiers, the simulated risk score is clamped:
$$\text{Risk}_{\text{sim}} = \max(0.0, \min(5.0, \text{Risk}_{\text{sim}}))$$
Status is then re-evaluated dynamically:
- **`CRITICAL`** if $\text{Risk} \ge 4.0$ or $T_{\text{max}} \ge 45.0^\circ\text{C}$.
- **`WARNING`** if $\text{Risk} \ge 2.0$ or $T_{\text{max}} \ge 40.0^\circ\text{C}$ or $Rain \ge 150.0\text{ mm}$.
- **`NORMAL`** otherwise.

---

## File Layout

### 1. `simulation_result.json`
Located at the project root, this file is overwritten with the latest simulation execution results. The format is:
```json
{
    "simulation_id": "8b51fe44-be1f-4bb2-b5e1-0c58e0a786ea",
    "name": "Simulation_temperature_increase_2.0_8b51fe44",
    "timestamp": "2026-06-26T00:03:00Z",
    "date": "2026-06-25",
    "scenario_type": "temperature_increase",
    "parameter_value": 2.0,
    "summary": {
        "average_max_temperature_before": 35.2,
        "average_max_temperature_after": 37.2,
        "average_rainfall_before": 12.5,
        "average_rainfall_after": 12.5,
        "average_risk_score_before": 1.2,
        "average_risk_score_after": 1.6,
        "transitions": {
            "normal_to_warning": 1,
            "normal_to_critical": 0,
            "warning_to_critical": 0,
            "no_change": 390,
            "status_decreased": 0
        }
    },
    "grids": [ ... ]
}
```

### 2. Historical Simulation Logs
Every run is logged under `state_history/simulations/` as `simulation_<date>_<simulation_id>.json` allowing historical listing and comparison of past runs via `get_simulation_history()`.

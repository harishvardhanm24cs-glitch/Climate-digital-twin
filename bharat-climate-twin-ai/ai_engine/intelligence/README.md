# Climate Intelligence Engine Package (`ai_engine/intelligence`)

The **Climate Intelligence Engine** is the core foundational layer that sits directly between the Digital Twin State Engine and downstream AI models (Rainfall Prediction, Temperature Forecasting, Anomaly Detection, Scenario Simulation, and Decision Support).

## Package Architecture

```
ai_engine/intelligence/
├── intelligence_engine.py       # Core validation, quality scoring, & serialization pipeline
├── intelligence_manager.py      # Module coordinator & lifecycle manager
├── intelligence_repository.py   # Repository wrapper insulating Digital Twin Core
├── intelligence_config.py       # Config thresholds & space integration placeholders
├── intelligence_models.py       # Strongly typed dataclasses & schemas
├── intelligence_exceptions.py   # Domain exceptions hierarchy
├── intelligence_logger.py       # Structured logger writing to logs/intelligence.log
├── event_dispatcher.py          # Pub/sub event system
└── README.md                    # Module documentation
```

## Execution

Running the standalone intelligence verification script:
```bash
py ai_engine/intelligence/intelligence_engine.py
```
Outputs normalized state serialization payloads to `intelligence_state.json`, `state_validation_report.json`, and `intelligence_quality.json`.

# Bharat Climate Twin AI - API Layer Documentation

This document describes the FastAPI API Layer designed for the Climate Digital Twin platform. The API serves as the interface between front-end components (e.g., Leaflet-based mapping dashboards) and the underlying Digital Twin State, Timeline, Spatial, Simulation, and Event engines.

It strictly adheres to the **Repository Pattern** and leverages FastAPI's Dependency Injection (`Depends`) to manage database sessions and engine instances.

---

## Architecture Overview

```mermaid
graph TD
    Client[Leaflet / Web Client] -->|HTTP Request| API[FastAPI Routing Layer]
    API -->|Depends| DB[PostgreSQL Session]
    API -->|Depends| Repo[StateRepository]
    API -->|Depends| Manager[StateManager]
    
    Manager --> Repo
    Repo --> DB
    
    API -->|Depends| Timeline[TimelineManager]
    API -->|Depends| Spatial[GeospatialTwinEngine]
    API -->|Depends| Sim[ScenarioSimulationEngine]
    API -->|Depends| Event[ClimateEventEngine]
    
    Timeline --> Manager
    Spatial --> Manager
    Sim --> Manager
    Event --> Manager
```

### Components

1. **API Router** ([state_routes.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py)): Defines all HTTP handlers, extracts query/path parameters, handles routing logic, and converts ORM data into structured schemas.
2. **API Schemas** ([api_schemas.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/schemas/api_schemas.py)): Defines request and response validation structures using Pydantic.
3. **API Entrypoint** ([main.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/api/main.py)): Main server configuration file containing CORS middleware configuration, database connectivity checks, and route mounting.

---

## Endpoint Specifications

### 1. Retrieve Current Climate States
* **Route**: `GET /current`
* **Summary**: Fetches the latest climate state observations across all grids.
* **Parameters**:
  * `date` (optional, `date` format): Target observation date. If omitted, the database is queried for the maximum available date.
  * `format` (optional, string): Options are `json` (default) or `geojson`.
* **Responses**:
  * **JSON Format** (`format=json`): Returns a list of `GridStateResponse` objects.
  * **GeoJSON Format** (`format=geojson`): Returns a GeoJSON `FeatureCollection` mapping grid geometries and their respective state variables as feature properties for Leaflet integration.
* **Controller**: [get_current_state](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py#L49-L82)

#### Response Example (`format=json`):
```json
[
  {
    "grid_id": "TN_GRID_000001",
    "timestamp": "2026-06-25T12:00:00",
    "rainfall": 12.5,
    "max_temperature": 35.0,
    "min_temperature": 24.0,
    "risk_score": 1.5,
    "status": "NORMAL",
    "version": 1,
    "last_updated": "2026-06-25T18:00:00"
  }
]
```

---

### 2. Query Historical Timelines (Aggregated)
* **Route**: `GET /history`
* **Summary**: Returns time-series observations for a single grid cell aggregated by daily, weekly, or monthly intervals.
* **Parameters**:
  * `grid_id` (required, string): Target grid cell identifier.
  * `start_date` (required, `date` format): Starting date boundary.
  * `end_date` (required, `date` format): Ending date boundary.
  * `resolution` (optional, string): Aggregation intervals. Choices: `daily` (default), `weekly`, `monthly`.
* **Controller**: [get_historical_timeline](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py#L85-L111)

#### Response Example (`resolution=weekly`):
```json
[
  {
    "start_date": "2026-06-01",
    "end_date": "2026-06-07",
    "average_max_temp": 34.2,
    "average_min_temp": 23.8,
    "total_rainfall": 45.3,
    "average_risk_score": 1.1
  }
]
```

---

### 3. Query Detailed Grid Observations
* **Route**: `GET /grid/{id}`
* **Summary**: Fetches chronological raw daily snapshots for a single grid cell.
* **Parameters**:
  * `id` (required, path parameter, string): Grid cell identifier.
  * `start_date` (optional, `date` format): Start window boundary.
  * `end_date` (optional, `date` format): End window boundary.
* **Controller**: [get_grid_observations](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py#L113-L133)

---

### 4. Sandbox Scenario Simulation
* **Route**: `POST /simulate`
* **Summary**: Runs a What-If climate modification simulation sandbox.
* **Request Body**: [SimulationRequest](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/schemas/api_schemas.py#L21-L34)
  ```json
  {
    "date": "2026-06-25",
    "scenario_type": "temperature_increase",
    "parameter_value": 2.5,
    "name": "2.5C Heatwave Simulation"
  }
  ```
  * *Available Scenarios*: `temperature_increase`, `rainfall_increase`, `rainfall_decrease`, `heatwave`, `drought`.
* **Responses**:
  * **200 OK**: Returns a `SimulationResponse` containing simulation summaries and affected grids.
* **Controller**: [run_sandbox_simulation](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py#L135-L159)

#### Response Example:
```json
{
  "simulation_id": "sim_8f3a61e2_4b9a",
  "name": "2.5C Heatwave Simulation",
  "timestamp": "2026-06-26T00:27:00Z",
  "date": "2026-06-25",
  "scenario_type": "temperature_increase",
  "parameter_value": 2.5,
  "summary": {
    "average_max_temperature_before": 34.5,
    "average_max_temperature_after": 37.0,
    "average_rainfall_before": 12.3,
    "average_rainfall_after": 12.3,
    "average_risk_score_before": 1.2,
    "average_risk_score_after": 2.1,
    "transitions": {
      "normal_to_warning": 14,
      "normal_to_critical": 2,
      "no_change": 375
    }
  },
  "grids": [
    {
      "grid_id": "TN_GRID_000001",
      "timestamp": "2026-06-25T12:00:00",
      "rainfall": 12.5,
      "max_temperature": 37.5,
      "min_temperature": 24.0,
      "risk_score": 2.5,
      "status": "WARNING",
      "version": 2,
      "last_updated": "2026-06-26T00:27:00"
    }
  ]
}
```

---

### 5. Anomaly Event Alerts
* **Route**: `GET /events`
* **Summary**: Returns active alerts for a target date (scans state engine and identifies high-risk event anomalies) or fetches the complete historical events log database.
* **Parameters**:
  * `date` (optional, `date` format): Targets event scanning on a specific date. If omitted, returns historical logs.
* **Controller**: [get_climate_events](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/backend/routes/state_routes.py#L161-L192)

#### Response Example:
```json
[
  {
    "event_id": "evt_4b2c18d4",
    "grid_id": "TN_GRID_000015",
    "event_type": "heavy_rainfall",
    "date": "2026-06-25",
    "severity": "CRITICAL",
    "confidence": 0.92,
    "description": "Critical heavy rainfall detected: 145.2mm.",
    "metrics": {
      "rainfall": 145.2,
      "historical_mean": 24.5
    },
    "status": "ACTIVE"
  }
]
```

---

## Front-End Integration with Leaflet

To render grid states dynamically onto a Leaflet map client, the front-end requests `/current?format=geojson`. Below is a representative integration snippet:

```javascript
// Fetch spatial grid states
fetch('http://localhost:8000/current?format=geojson')
  .then(response => response.json())
  .then(geoJsonData => {
    // Initialize leaflet geoJSON layer
    L.geoJSON(geoJsonData, {
      style: function(feature) {
        // Color grid cell based on its risk/warning status
        switch (feature.properties.status) {
          case 'CRITICAL': return { color: "#ff3b30", fillOpacity: 0.6 };
          case 'WARNING':  return { color: "#ffcc00", fillOpacity: 0.5 };
          default:         return { color: "#34c759", fillOpacity: 0.2 };
        }
      },
      onEachFeature: function (feature, layer) {
        // Add detailed tooltip information popup
        layer.bindPopup(`
          <strong>Grid ID:</strong> ${feature.properties.grid_id}<br/>
          <strong>Temp Range:</strong> ${feature.properties.min_temperature}°C - ${feature.properties.max_temperature}°C<br/>
          <strong>Rainfall:</strong> ${feature.properties.rainfall} mm<br/>
          <strong>Risk Score:</strong> ${feature.properties.risk_score}
        `);
      }
    }).addTo(map);
  });
```

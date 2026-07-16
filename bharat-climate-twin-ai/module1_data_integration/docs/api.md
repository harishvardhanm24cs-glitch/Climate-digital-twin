# Module 1 REST API Specifications

## Data Source Management Endpoints

### 1. `GET /api/v1/data-sources`
Returns the complete registered catalog of official national climate data sources.

**Response Payload**:
```json
{
  "total_sources": 5,
  "sources": {
    "IMD": {
      "name": "India Meteorological Department (IMD)",
      "type": "Gridded Precipitation & Temperature",
      "status": "CONNECTED",
      "file_count": 1420
    }
  }
}
```

### 2. `GET /api/v1/data-sources/health`
Triggers real-time health checks across registered endpoints.

**Response Payload**:
```json
{
  "overall_health_passed": true,
  "checked_sources_count": 5,
  "sources_health": {
    "IMD": {
      "status": "CONNECTED",
      "latency_ms": 14.2,
      "healthy": true
    }
  }
}
```

# Bharat Climate Twin AI (भारत क्लाइमेट ट्विन एआई)

An AI-Powered Digital Twin of India's Climate. This system integrates historical gridded weather data from the India Meteorological Department (IMD) and real-time remote sensing telemetry from INSAT satellites to construct an interactive, predictive digital model of India's climate ecosystems.

---

## 🌎 System Overview

Bharat Climate Twin AI simulates monsoon progression, ocean thermal surges, agricultural heat stresses, and Himalayan glacial runoffs. By utilizing deep learning models alongside physical climate equations, the system delivers real-time forecasting, hazard alerts, and scenario projection under various IPCC Shared Socioeconomic Pathways (SSP).

### 🛠️ Technology Stack
*   **Frontend**: React (TypeScript) + Leaflet (Spatial mapping) + Recharts & Chart.js (Telemetry charts)
*   **Backend**: FastAPI (Python 3.14) + SQLAlchemy ORM (PostgreSQL) + Uvicorn
*   **AI/ML Engine**: PyTorch (Neural monsoonal dynamics) + XGBoost (Regional anomaly classification) + Xarray & Rasterio (Geospatial data handling)
*   **Database**: PostgreSQL + PostGIS extension (Spatial index queries)
*   **Ingestion**: IMD Gridded Datasets (.GRD, NetCDF4) + INSAT-3D/3DR Imager/Sounder streams (HDF5)

---

## 📂 Project Architecture

The workspace is organized into modular services to split domain logic:

```
bharat-climate-twin-ai/
├── frontend/             # React spatial dashboard & telemetry UI
├── backend/              # FastAPI REST endpoints & spatial queries
├── ai-engine/            # PyTorch monsoonal forecast & feature training
├── climate-twin-core/    # Physical simulation math & risk index engine
├── database/             # PostGIS schemas, seed scripts, migrations
├── data/                 # Raw/processed ingestion stores (IMD, INSAT)
├── notebooks/            # Jupyter research & spatial analysis prototypes
├── docs/                 # API telemetry specs & mathematical models
├── deployment/           # Docker Compose scripts & K8s specifications
└── tests/                # PyTest suite for Core, Backend, & AI
```

For domain-specific details, refer to the individual `README.md` files located in each directory.

---

## ⚡ Development Setup

### Prerequisites
*   Docker & Docker Compose
*   Python 3.11+ / Node.js 18+
*   PostgreSQL + PostGIS (or run via Docker)

### 1. Ingestion Datasets Setup
Place your raw climate datasets into the correct organized folders under `data/raw/`:
*   **Rainfall (.nc)**: `data/raw/rainfall/`
*   **Maximum Temperature (.GRD)**: `data/raw/max_temperature/`
*   **Minimum Temperature (.GRD)**: `data/raw/min_temperature/`

The folder layout of the data store is as follows:
```
data/
└── raw/
    ├── rainfall/          # NetCDF rainfall datasets
    ├── max_temperature/   # Binary maximum temperature datasets
    └── min_temperature/   # Binary minimum temperature datasets
```

### 2. Inspecting Datasets
To run inspections on the gridded datasets, use the analyzer scripts located in the `notebooks/` directory:
```bash
# Analyze Rainfall NetCDF files
python notebooks/inspect_rainfall.py

# Analyze Max Temperature GRD files
python notebooks/inspect_max_temperature.py

# Analyze Min Temperature GRD files
python notebooks/inspect_min_temperature.py
```

### 3. Launch Stack via Docker
Deploy the full local stack (Postgres/PostGIS, FastAPI Server, React client) using:
```bash
docker-compose -f deployment/docker-compose.dev.yml up --build
```
The application will map:
*   Frontend: `http://localhost:3000`
*   Backend docs: `http://localhost:8000/docs`
*   Postgres Telemetry: `localhost:5432`

---

## 🚀 Next Development Phase
The next phase (Phase 2B) will implement the spatial-temporal ETL pipeline:
1.  **Ingestion/Resampling**: Downsample high-resolution rainfall data (0.25°) or upsample temperature datasets (1.0°) onto a uniform 0.25° coordinate mesh covering India.
2.  **Imputation & Cleaning**: Mask out of bounds values and handle `99.9` temperature NoData cells.
3.  **Database Seeding**: Populate the PostgreSQL database tables with the preprocessed gridded datasets.

---

## 📚 Scientific References
1. **India Meteorological Department (IMD)**: High-resolution daily gridded temperature (1° x 1° and 0.5° x 0.5°) and daily rainfall (0.25° x 0.25°) datasets.
2. **ISRO/INSAT-3D/3DR**: Meteorological satellite payloads carrying multi-spectral Imager (6 bands) and Infrared Sounder (19 bands) for atmospheric profiles.
3. **IPCC SSP Baseline Model**: Scenario simulation parameters conforming to CMIP6 protocols for South-East Asian climatology.

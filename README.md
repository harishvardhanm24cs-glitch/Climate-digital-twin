# 🌎 Bharat Climate Twin AI (भारत क्लाइमेट ट्विन एआई)

An AI-Powered Digital Twin and Climate Simulation Sandbox of India's Ecosystems. This system integrates historical gridded weather data from the India Meteorological Department (IMD) and real-time remote sensing telemetry from INSAT satellites to construct an interactive, predictive digital model of India's climate.

---

## 🧭 System Architecture

```mermaid
graph TD
    subgraph Raw Data Ingestion
        A1[IMD Gridded Daily Data .GRD/NetCDF4] --> B[ETL Ingestion Pipeline]
        A2[INSAT-3D/3DR Satellite Streams HDF5] --> B
    end

    subgraph Data Pipeline & Database
        B -->|Resample & Harmonize| C[PostgreSQL + PostGIS Database]
        B -->|Verify & Validate| D[Data Ingestion Quality Reports]
    end

    subgraph Backend & AI Core
        C -->|Spatial Queries| E[FastAPI REST Backend]
        C -->|Feature Arrays| F[PyTorch & XGBoost AI Engine]
        F -->|Anomaly & SPI Indices| C
        F -->|Forecasting Telemetry| E
    end

    subgraph Frontend Client
        E -->|REST API Endpoints| G[React Frontend Client]
        G -->|Module 1| H1[National Data Ingestion Pipeline]
        G -->|Module 2| H2[PostGIS Spatial-Temporal Grid & NLQ]
        G -->|Module 3| H3[AI Climate Analysis & Predictions]
        G -->|Sandbox| H4[Climate Sandbox Scenario Playback]
    end

    style G fill:#003366,stroke:#00eeff,stroke-width:2px,color:#fff
    style C fill:#1a331a,stroke:#33cc33,stroke-width:2px,color:#fff
    style F fill:#330033,stroke:#cc33cc,stroke-width:2px,color:#fff
```

---

## 🛠️ Technology Stack

*   **Frontend**: React (TypeScript) + Vite + Recharts (Dynamic charts) + Lucide Icons + Vanilla CSS (Custom High-Tech HUD Styling)
*   **Backend**: FastAPI (Python 3.11+) + SQLAlchemy ORM (PostgreSQL) + Uvicorn
*   **AI/ML Engine**: PyTorch (Monsoonal forecast modeling) + XGBoost (Regional anomaly classification) + Xarray & Rasterio (Geospatial data handling)
*   **Database**: PostgreSQL + PostGIS extension (Spatial index queries)
*   **Ingestion Formats**: IMD Gridded Datasets (.GRD, NetCDF4) + INSAT-3D/3DR Imager/Sounder streams (HDF5)

---

## 📂 Project Architecture

The repository contains two main blocks: the top-level **Vite + React frontend client** and the nested **Bharat Climate Twin AI backend & models workspace**.

```
Climate-digital-twin/ (Root Directory)
├── src/                    # Frontend React codebase
│   ├── assets/             # Images and system logos
│   ├── components/         # Interactive UI elements
│   │   ├── module1/        # Ingestion, validation & lineage dashboards
│   │   ├── module2/        # PostGIS grid, twin health & Natural Language Query (NLQ)
│   │   ├── module3/        # Climate anomalies, SPI indices, and model forecasts
│   │   ├── ClimateGlobe.tsx # Core globe visualizer
│   │   └── RegionalTwin.tsx # Regional hotspot inspector
│   ├── utils/              # Client-side numerical simulation algorithms
│   └── App.tsx             # Main dashboard shell & routing controller
├── public/                 # Static public assets
├── index.html              # HTML entry point
├── package.json            # Node.js dependencies and run scripts
│
└── bharat-climate-twin-ai/ # Backend & Machine Learning Services
    ├── backend/            # FastAPI REST endpoints & spatial queries
    ├── ai-engine/          # PyTorch training, inference, and feature mapping
    ├── climate-twin-core/  # Physical equations, risk metrics, and SPI solver
    ├── database/           # PostGIS schemas, migration scripts, and seeds
    ├── data/               # Local data store (Excluded from Git; structure matches below)
    ├── notebooks/          # Ingestion analyzers & research prototypes
    ├── deployment/         # Docker Compose configurations
    └── tests/              # PyTest test suite (conftest, backend, ai, core)
```

---

## 🚀 Interactive Modules & Capabilities

### 🌐 1. Climate Sandbox Simulation
*   **Scenario Modeling**: Simulates climate change progression (2020 - 2100) under different IPCC SSPs (SSP1, SSP2, SSP5).
*   **Policy Interventions**: Allows tweaking parameters like fossil fuel phase-out year, reforestation rates, and renewable energy share to observe impact on telemetry.
*   **Feedback Loops**: Visualizes the effect of positive feedbacks (e.g., Arctic albedo loss, permafrost release, Amazon rainforest collapse).
*   **Disaster Shocks**: Users can manually trigger extreme events (forest fires, monsoonal shifts, extreme heatwaves, cyclones) to observe offsets in global sea levels, CO2 concentration, and temperature.

### 📡 2. Data Ingestion Pipeline (Module 1)
*   **Telemetry Acquisition**: Monitors active streams from IMD gridded datasets and INSAT satellites.
*   **Schema Harmonization**: Downsamples/upsamples varying input grid sizes (0.25° to 1.0°) onto a uniform 0.25° mesh.
*   **Validation & Lineage**: Visualizes data cleaning status, missing values (99.9), out-of-bounds cells, and dataset dependency graphs.

### 🔮 3. Digital Twin Hub (Module 2)
*   **Spatial-Temporal Grid**: Maps variables across a spatial grid synced with PostGIS.
*   **Synchronicity Engine**: Compares predictions with real-world weather station records to calculate drift metrics.
*   **AI query interface**: Supports Natural Language Queries (NLQ) to ask questions about the digital twin (e.g., *“Show districts in Tamil Nadu with negative rainfall anomalies in 2024”*).

### 📊 4. Climate Analysis (Module 3)
*   **Anomaly Detection**: Tracks spatial and temporal climate outliers.
*   **SPI Indices**: Standardized Precipitation Index solver to identify hydrological drought levels.
*   **AI readiness**: Visualizes feature distributions, correlations, and dataset statistics prepared for deep learning ingestion.

---

## ⚡ Local Development Setup

### Prerequisites
*   [Node.js](https://nodejs.org/) (v18+)
*   [Python](https://www.python.org/) (v3.11+)
*   [PostgreSQL](https://www.postgresql.org/) with [PostGIS](https://postgis.net/) extension enabled (or via Docker)

---

### 🖥️ Frontend Client Setup

1. From the root directory, install npm packages:
   ```bash
   npm install
   ```
2. Launch the frontend development server:
   ```bash
   npm run dev
   ```
3. Open `http://localhost:5173` (or the terminal-provided URL) in your browser.

---

### 🐍 Backend & Model Services Setup

1. Change directory to the backend workspace:
   ```bash
   cd bharat-climate-twin-ai
   ```

2. **Data Directory Setup**:
   Ensure you place raw dataset files under `data/raw/`. 

   > [!IMPORTANT]
   > Files inside `data/` are automatically ignored from Git commits due to size limits. Maintain the following directory layout locally:
   ```
   data/
   └── raw/
       ├── rainfall/          # NetCDF daily rainfall files (.nc)
       ├── max_temperature/   # Binary maximum temperature daily datasets (.GRD)
       └── min_temperature/   # Binary minimum temperature daily datasets (.GRD)
   ```

3. **Verify Raw Datasets**:
   Run inspection scripts to verify your local files match target NetCDF/GRD properties:
   ```bash
   python notebooks/inspect_rainfall.py
   python notebooks/inspect_max_temperature.py
   python notebooks/inspect_min_temperature.py
   ```

4. **Start Stack via Docker**:
   Build and start the PostGIS database, FastAPI server, and worker containers:
   ```bash
   docker-compose -f deployment/docker-compose.dev.yml up --build
   ```
   *   FastAPI docs will be available at `http://localhost:8000/docs`.
   *   PostgreSQL will run on `localhost:5432`.

---

### 🧪 Running Backend Tests

Ensure test dependencies are installed in your Python environment and execute:
```bash
pip install pytest pytest-cov pytest-asyncio httpx
pytest tests/
```

To review test coverage metrics:
```bash
pytest --cov=backend --cov=ai-engine --cov=climate-twin-core tests/ --cov-report=html
```
Open `htmlcov/index.html` in a web browser to inspect visual coverage lines.

---

## 📚 Scientific References
1. **India Meteorological Department (IMD)**: Daily gridded temperature (1.0° & 0.5°) and daily rainfall (0.25°) datasets.
2. **ISRO/INSAT-3D/3DR**: Multi-spectral Satellite Imager and Atmospheric Sounder telemetry streams.
3. **IPCC SSP Pathways**: CMIP6 protocols governing South-East Asian climatology projection.

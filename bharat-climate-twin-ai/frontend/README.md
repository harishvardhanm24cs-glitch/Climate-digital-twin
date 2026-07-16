# 💻 Bharat Climate Twin AI — Frontend Service

The frontend service provides a high-performance web dashboard built in React and TypeScript. It features interactive geographical overlays, time-series telemetry charts, policy intervention controls, and real-time alerts.

---

## 📂 Directory Layout

The frontend uses a structured React application tree:

```
frontend/
├── public/               # Static assets & index.html
├── src/
│   ├── assets/           # Global styles, fonts, SVG icons
│   ├── components/       # Reusable UI widgets (cards, gauges, modal alerts)
│   ├── pages/            # Core dashboard screens (Main Console, Regional Twins, AI Telemetry)
│   ├── services/         # API HTTP handlers (Axios bindings connecting to FastAPI)
│   ├── hooks/            # Custom React hooks (useMapLayers, useSimulationRun)
│   ├── utils/            # Geographic formatters, unit converter utilities
│   ├── App.tsx           # Layout wrapper & core route mappings
│   └── main.tsx          # Client engine entrypoint
├── package.json          # Node scripts & dependencies
└── tsconfig.json         # TypeScript compiler configurations
```

---

## 🛠️ Tech Stack & Key Libraries

*   **Vite**: Fast bundling and hot module replacement.
*   **React Leaflet & Leaflet.js**: Geospatial rendering (IMD grid vector polygons, heat overlays, weather station coordinates).
*   **Recharts & Chart.js**: Historical telemetry trends and prediction forecasts (monsoon cycles, carbon metrics).
*   **Framer Motion**: HUD animations and transitions.
*   **Axios**: API requests to backend with interceptor handling.

---

## ⚡ Setup & Launch

### 1. Configure environment variables
Create a `.env` file under the `frontend/` directory:
```env
VITE_API_URL=http://localhost:8000/api/v1
```

### 2. Install dependencies
```bash
npm install
```

### 3. Launch dev client
```bash
npm run dev
```
The console will start at `http://localhost:5173`.

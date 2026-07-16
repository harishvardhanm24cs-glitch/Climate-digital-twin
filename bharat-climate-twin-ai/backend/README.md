# ⚙️ Bharat Climate Twin AI — Backend Service

The backend service is built using **FastAPI** to deliver high-performance, asynchronous REST endpoints for spatial coordinate queries, climate simulations, and disaster simulations. It interfaces with a **PostgreSQL/PostGIS** database via SQLAlchemy.

---

## 📂 Directory Layout

The backend directory conforms to clean-architecture principles for Python APIs:

```
backend/
├── api/                  # Core api wrapper & route loading
├── routes/               # API endpoint handlers (monsoon.py, simulation.py, geo.py)
├── services/             # Core business logic services (monsoon prediction, postgis queries)
├── models/               # SQLAlchemy ORM models (PostGIS spatial tables)
├── schemas/              # Pydantic schemas for request validation & serialization
├── middleware/           # FastAPI CORS, authentication, and execution metrics middlewares
├── config/               # Pydantic-Settings file configuration and DB engine setups
├── main.py               # FastAPI entrypoint application
└── requirements.txt      # Python dependencies (fastapi, sqlalchemy, geoalchemy2, psycopg2)
```

---

## 🛠️ Tech Stack & Key Libraries

*   **FastAPI**: Modern, asynchronous web framework.
*   **SQLAlchemy & GeoAlchemy2**: Python SQL toolkit and Object Relational Mapper (ORM), with explicit support for PostGIS spatial types (Geometries, Geography).
*   **Psycopg2 / Asyncpg**: Database adapters for PostgreSQL.
*   **Pydantic**: Data validation and settings management using Python type annotations.
*   **PyTest**: Unit and integration testing suite.

---

## ⚡ Setup & Launch

### 1. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
Create a `.env` file under `backend/`:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/bharat_climate_twin
API_V1_STR=/api/v1
```

### 4. Run development server
```bash
uvicorn main:app --reload
```
The documentation will be available at `http://localhost:8000/docs` (Swagger UI).

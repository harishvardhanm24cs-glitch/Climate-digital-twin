import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from backend.database.database import verify_connection_with_retry
from backend.routes.state_routes import router as state_router
from backend.routes.prediction_routes import router as prediction_router

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("climate_database")

# Initialize FastAPI App
app = FastAPI(
    title="Bharat Climate Twin AI - API Layer",
    description="Backend API Layer for the Climate Digital Twin, Synchronizations, Timelines, AI Predictions, Scenarios, and Alerts.",
    version="1.2.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS (allow all origins to prepare for frontend Leaflet dashboard integration)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register state and prediction routes
app.include_router(state_router)
app.include_router(prediction_router)


@app.on_event("startup")
def startup_db_verification():
    """
    Verify PostgreSQL database connectivity on server startup with exponential backoff retries.
    """
    logger.info("Starting FastAPI server. Verifying PostgreSQL connectivity...")
    try:
        connection_ok = verify_connection_with_retry(retries=3, initial_delay=1.0)
        if connection_ok:
            logger.info("PostgreSQL database connection verified successfully on startup.")
        else:
            logger.warning("Database connection checks completed but failed to verify.")
    except Exception as e:
        logger.error(f"PostgreSQL database connection failed on startup: {str(e)}")


@app.get("/", include_in_schema=False)
def root_redirect():
    """
    Redirects root requests to `/docs` Swagger page for easy API navigation.
    """
    return RedirectResponse(url="/docs")

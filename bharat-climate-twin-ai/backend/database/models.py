from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean, text, UniqueConstraint, Index
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from backend.database.database import Base

class ClimateGrid(Base):
    """
    SQLAlchemy ORM Model representing the climate_grid table.
    Stores daily grid-level observations, rolling averages, anomalies, indicators, and spatial points.
    """
    __tablename__ = "climate_grid"
    __table_args__ = (
        UniqueConstraint("grid_id", "observation_date", name="uq_grid_id_date"),
        Index("idx_climate_grid_id_date", "grid_id", "observation_date"),
        Index("idx_climate_grid_date", "observation_date"),
        {"schema": "climate"}
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    grid_id = Column(String(50), nullable=False)
    observation_date = Column(Date, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    rainfall = Column(Float)
    max_temperature = Column(Float)
    min_temperature = Column(Float)
    temperature_range = Column(Float)
    rainfall_7day_avg = Column(Float)
    rainfall_30day_avg = Column(Float)
    temperature_7day_avg = Column(Float)
    temperature_30day_avg = Column(Float)
    heatwave_indicator = Column(Boolean, default=False)
    drought_indicator = Column(Boolean, default=False)
    risk_score = Column(Float, default=0.0)
    
    # PostGIS geometry column (Point, 4326 SRID)
    geom = Column(Geometry(geometry_type="POINT", srid=4326, spatial_index=True))
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class DatasetMetadata(Base):
    """
    SQLAlchemy ORM Model representing dataset_metadata.
    Tracks imports and information about raw/processed datasets.
    """
    __tablename__ = "dataset_metadata"
    __table_args__ = {"schema": "climate"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    dataset_name = Column(String(100), nullable=False, unique=True)
    source = Column(String(100))
    resolution = Column(String(50))
    coordinate_system = Column(String(50))
    import_time = Column(DateTime, server_default=func.now())
    record_count = Column(Integer, default=0)

class PipelineExecution(Base):
    """
    SQLAlchemy ORM Model representing pipeline_execution.
    Tracks execution history and telemetry of the ETL pipeline.
    """
    __tablename__ = "pipeline_execution"
    __table_args__ = {"schema": "climate"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_time = Column(DateTime, server_default=func.now())
    records_processed = Column(Integer, default=0)
    records_inserted = Column(Integer, default=0)
    status = Column(String(50), nullable=False)
    errors = Column(String)

class SpatialRegions(Base):
    """
    SQLAlchemy ORM Model representing spatial_regions.
    Stores geometries and statistics for regional administrative areas.
    """
    __tablename__ = "spatial_regions"
    __table_args__ = (
        UniqueConstraint("district", "state", name="uq_district_state"),
        {"schema": "climate"}
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    district = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    grid_count = Column(Integer, default=0)
    
    # Bounding box of the region
    bounding_box = Column(Geometry(geometry_type="POLYGON", srid=4326, spatial_index=True))

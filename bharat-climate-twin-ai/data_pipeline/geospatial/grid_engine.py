import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from abc import ABC, abstractmethod
import logging

# Logger setup
logger = logging.getLogger("climate_data_pipeline")

class GriddedRasterParser(ABC):
    """
    Abstract base class defining interface for future gridded raster loaders
    (e.g., INSAT, Bhuvan, MOSDAC) in NetCDF, HDF5, or GeoTIFF formats.
    """

    @abstractmethod
    def load_gridded_data(self, file_path: str, parameter_name: str) -> pd.DataFrame:
        """
        Loads spatial-temporal arrays from satellite raster datasets and transforms 
        them into a standardized tabular format: ['date', 'latitude', 'longitude', 'value_col'].
        """
        pass


class INSATHDF5Parser(GriddedRasterParser):
    """
    Geospatial parser for INSAT Imager and Sounder HDF5 datasets.
    Extracts grid dimensions, parses meteorological variables, and aligns coordinates.
    """

    def load_gridded_data(self, file_path: str, parameter_name: str) -> pd.DataFrame:
        logger.info(f"Opening INSAT HDF5 product: {file_path} for parameter {parameter_name}")
        logger.warning("INSAT HDF5 parser running in compatibility/mock mode.")
        return pd.DataFrame(columns=["date", "latitude", "longitude", parameter_name])


class MOSDACNetCDFParser(GriddedRasterParser):
    """
    Geospatial parser for MOSDAC NetCDF4 products (e.g. daily precipitation maps).
    """

    def load_gridded_data(self, file_path: str, parameter_name: str) -> pd.DataFrame:
        logger.info(f"Opening MOSDAC NetCDF4 product: {file_path} for parameter {parameter_name}")
        logger.warning("MOSDAC NetCDF parser running in compatibility/mock mode.")
        return pd.DataFrame(columns=["date", "latitude", "longitude", parameter_name])


class BhuvanWMSParser(GriddedRasterParser):
    """
    Geospatial parser for Bhuvan Web Map Service (WMS) geo-encoded imagery and vector tiles.
    """

    def load_gridded_data(self, file_path: str, parameter_name: str) -> pd.DataFrame:
        logger.info(f"Requesting Bhuvan WMS capabilities for layer: {parameter_name}")
        logger.warning("Bhuvan WMS parser running in compatibility/mock mode.")
        return pd.DataFrame(columns=["date", "latitude", "longitude", parameter_name])


class GeospatialGridEngine:
    """
    Discretizes coordinate-level climate records into standardized geographic grids.
    Filters observations within Tamil Nadu boundaries, assigns persistent sequential grid cell IDs,
    calculates derived features, and formats WKT strings for PostGIS.
    """

    def __init__(self, resolution: float = 0.25):
        """
        Initializes the grid engine with a configured spacing resolution.
        - resolution: Grid spacing in degrees (default 0.25, approx. 27.5 km)
        """
        self.resolution = resolution
        
        # Approximate Tamil Nadu Geographic Bounding Box
        self.tn_bounds = {
            "min_lat": 8.0,
            "max_lat": 13.6,
            "min_lon": 76.25,
            "max_lon": 80.35
        }
        logger.info(f"Initialized Geospatial Climate Grid Engine with resolution {self.resolution}°")

    def is_within_tamil_nadu(self, lat: float, lon: float) -> bool:
        """
        Validates if coordinates fall within the Tamil Nadu geographic boundary box.
        """
        lat_in = self.tn_bounds["min_lat"] <= lat <= self.tn_bounds["max_lat"]
        lon_in = self.tn_bounds["min_lon"] <= lon <= self.tn_bounds["max_lon"]
        return lat_in and lon_in

    def to_wkt_point(self, lat: float, lon: float) -> str:
        """
        Constructs a standard PostGIS Well-Known Text (WKT) point with EPSG:4326 SRID prefix.
        Format: SRID=4326;POINT(longitude latitude)
        """
        return f"SRID=4326;POINT({lon:.4f} {lat:.4f})"

    def discretize_records(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Processes climate records:
        1. Filters coordinates to boundaries of Tamil Nadu.
        2. Discovers unique coordinates and maps them to persistent sequential grid IDs (TN_GRID_000001, etc.).
        3. Formats temp ranges, rounding precisions, and WKT geometries for PostGIS compatibility.
        """
        logger.info("GeospatialGridEngine: Executing spatial grid mapping pipeline")
        
        # Verify required columns
        required = ["date", "latitude", "longitude", "rainfall", "max_temperature", "min_temperature"]
        for col in required:
            if col not in df.columns:
                raise KeyError(f"Geospatial grid ingestion requires column: '{col}'")

        df_copy = df.copy()

        # Step 1: Filter spatial coordinates to Tamil Nadu Bounding Box
        logger.info("Filtering observations to Tamil Nadu bounds")
        in_tn_mask = (
            (df_copy["latitude"] >= self.tn_bounds["min_lat"]) & 
            (df_copy["latitude"] <= self.tn_bounds["max_lat"]) & 
            (df_copy["longitude"] >= self.tn_bounds["min_lon"]) & 
            (df_copy["longitude"] <= self.tn_bounds["max_lon"])
        )
        df_tn = df_copy[in_tn_mask].copy()
        
        if len(df_tn) == 0:
            logger.warning("No records found within Tamil Nadu bounds during discretization.")
            return pd.DataFrame(columns=[
                "grid_id", "date", "latitude", "longitude", 
                "rainfall", "max_temperature", "min_temperature", 
                "temperature_range", "geom_wkt"
            ])

        # Step 2: Establish sequential persistent Grid IDs
        logger.info("Mapping unique spatial coordinates to persistent sequential IDs (e.g. TN_GRID_000001)")
        unique_coords = df_tn[["latitude", "longitude"]].drop_duplicates().sort_values(by=["latitude", "longitude"]).reset_index(drop=True)
        unique_coords["grid_id"] = [f"TN_GRID_{i+1:06d}" for i in range(len(unique_coords))]
        
        # Merge mappings back
        df_tn = pd.merge(df_tn, unique_coords, on=["latitude", "longitude"], how="left")

        # Step 3: Group/aggregate observations (if overlaps occur, otherwise just formats)
        logger.info("Aggregating overlaps per cell (grouping on grid_id, date)")
        grouped = df_tn.groupby(["grid_id", "latitude", "longitude", "date"]).agg({
            "rainfall": "mean",
            "max_temperature": "mean",
            "min_temperature": "mean"
        }).reset_index()

        # Step 4: Derive temperature ranges and format WKT point representations
        logger.info("Generating WKT geometries and derived features")
        
        # Round columns to maintain precision standards
        grouped["latitude"] = grouped["latitude"].round(4)
        grouped["longitude"] = grouped["longitude"].round(4)
        grouped["rainfall"] = grouped["rainfall"].round(2)
        grouped["max_temperature"] = grouped["max_temperature"].round(2)
        grouped["min_temperature"] = grouped["min_temperature"].round(2)
        
        # Calculate temperature range (max_temperature - min_temperature)
        grouped["temperature_range"] = (grouped["max_temperature"] - grouped["min_temperature"]).round(2)
        
        # Create PostGIS WKT Point string
        grouped["geom_wkt"] = grouped.apply(lambda r: self.to_wkt_point(r["latitude"], r["longitude"]), axis=1)

        # Rearrange to standard columns layout
        final_cols = [
            "grid_id", "date", "latitude", "longitude", 
            "rainfall", "max_temperature", "min_temperature", 
            "temperature_range", "geom_wkt"
        ]
        return grouped[final_cols].sort_values(by=["grid_id", "date"]).reset_index(drop=True)

import os
import logging
import xarray as xr
from typing import Optional

logger = logging.getLogger("climate_data_pipeline")

class RainfallLoader:
    """
    Loader module for reading and parsing daily gridded rainfall datasets in NetCDF format.
    Uses xarray and netcdf4 under the hood.
    """
    
    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}

    def load(self, file_path: str) -> xr.Dataset:
        """
        Reads NetCDF daily files, extracts coordinates/dimensions/variables and returns xr.Dataset.
        Raises FileNotFoundError if file is missing.
        Raises ValueError if extension is unsupported.
        Raises IOError if dataset read fails.
        """
        logger.info(f"RainfallLoader: Ingesting dataset from path: '{file_path}'")
        
        if not os.path.exists(file_path):
            error_msg = f"Rainfall file does not exist: {file_path}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
            
        _, ext = os.path.splitext(file_path.lower())
        if ext not in [".nc", ".nc4", ".netcdf"]:
            error_msg = f"RainfallLoader does not support extension: '{ext}'"
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        try:
            # Load with xarray
            dataset = xr.open_dataset(file_path)
            
            # Metadata detection
            coords = list(dataset.coords.keys())
            dims = dict(dataset.sizes)  # sizes is a dict in modern xarray
            variables = list(dataset.data_vars.keys())
            
            logger.info(f"Dataset loaded. Type: Rainfall, Size: {os.path.getsize(file_path)} bytes, "
                        f"Dimensions: {dims}, Variables: {variables}")
            
            # Detect coordinate variables
            lat_axis = [c for c in coords if "lat" in c.lower()]
            lon_axis = [c for c in coords if "lon" in c.lower()]
            time_axis = [c for c in coords if "time" in c.lower()]
            
            if lat_axis:
                logger.info(f"Detected latitude coordinate axis: '{lat_axis[0]}'")
            if lon_axis:
                logger.info(f"Detected longitude coordinate axis: '{lon_axis[0]}'")
            if time_axis:
                logger.info(f"Detected time coordinate axis: '{time_axis[0]}' (Length: {len(dataset[time_axis[0]])})")
            else:
                logger.warning("No explicit temporal axis detected in NetCDF coordinates.")
                
            return dataset
        except Exception as e:
            error_msg = f"Failed to parse NetCDF dataset '{file_path}': {str(e)}"
            logger.error(error_msg)
            raise IOError(error_msg)

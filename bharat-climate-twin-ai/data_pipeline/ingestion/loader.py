import os
import logging
from typing import Union, Optional
from data_pipeline.ingestion.rainfall_loader import RainfallLoader
from data_pipeline.ingestion.temperature_loader import TemperatureLoader

logger = logging.getLogger("climate_data_pipeline")

class LoaderFactory:
    """
    Factory to construct data loaders dynamically based on file extensions.
    Maps .nc/.nc4/.netcdf to RainfallLoader and .grd to TemperatureLoader.
    """
    
    @staticmethod
    def get_loader(file_path: str, config: Optional[dict] = None) -> Union[RainfallLoader, TemperatureLoader]:
        """
        Detects file extension and returns an initialized loader instance.
        Raises ValueError for unsupported formats.
        """
        _, ext = os.path.splitext(file_path.lower())
        
        if ext in [".nc", ".nc4", ".netcdf"]:
            logger.debug(f"LoaderFactory: Resolving RainfallLoader for file: {file_path}")
            return RainfallLoader(config)
        elif ext == ".grd":
            logger.debug(f"LoaderFactory: Resolving TemperatureLoader for file: {file_path}")
            return TemperatureLoader(config)
        else:
            error_msg = f"LoaderFactory: Unsupported file extension '{ext}' for file: '{file_path}'"
            logger.error(error_msg)
            raise ValueError(error_msg)

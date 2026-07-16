import os
import re
import logging
import numpy as np
from typing import Optional, Dict
from dataclasses import dataclass, field

logger = logging.getLogger("climate_data_pipeline")

@dataclass
class TemperatureDataset:
    """
    Structured representation of gridded temperature datasets extracted from binary GRD files.
    """
    filename: str
    relative_path: str
    parameter: str  # "max_temperature" or "min_temperature"
    year: int
    data: np.ndarray  # Shape: (days, rows, cols)
    rows: int = 31
    cols: int = 31
    days: int = 0
    nodata_value: float = 99.9
    cell_resolution: float = 1.0
    bounding_box: Dict[str, float] = field(default_factory=lambda: {
        "lat_min": 7.5,
        "lat_max": 37.5,
        "lon_min": 67.5,
        "lon_max": 97.5
    })
    crs: str = "EPSG:4326 (WGS 84)"


class TemperatureLoader:
    """
    Loader module for reading flat binary .GRD gridded files.
    IMD temperature gridded datasets typically consist of float32 values of shape (days, 31, 31).
    """

    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}

    def load(self, file_path: str) -> TemperatureDataset:
        """
        Loads the flat binary GRD file, parses daily 31x31 grids, and returns a structured TemperatureDataset.
        Raises FileNotFoundError if file is missing.
        Raises ValueError if file extension is unsupported or file shape is incorrect.
        Raises IOError if dataset read fails.
        """
        logger.info(f"TemperatureLoader: Ingesting dataset from path: '{file_path}'")
        
        if not os.path.exists(file_path):
            error_msg = f"Temperature file does not exist: {file_path}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
            
        _, ext = os.path.splitext(file_path.lower())
        if ext != ".grd":
            error_msg = f"TemperatureLoader does not support extension: '{ext}'"
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        filename = os.path.basename(file_path)
        
        # Detect parameters from file name (max vs min)
        if "max" in filename.lower():
            parameter = "max_temperature"
        elif "min" in filename.lower():
            parameter = "min_temperature"
        else:
            parameter = "temperature"
            
        # Extract year from file name
        year_match = re.search(r"\d{4}", filename)
        year = int(year_match.group(0)) if year_match else 0
        
        try:
            # Read flat binary file (single precision 4-byte float32 elements)
            data_flat = np.fromfile(file_path, dtype=np.float32)
            total_elements = len(data_flat)
            
            # IMD 1-degree temperature grid size is always 31x31 (961 grid points)
            rows, cols = 31, 31
            grid_size = rows * cols
            
            if total_elements % grid_size != 0:
                error_msg = (f"Temperature GRD file size '{total_elements}' is not a multiple of "
                             f"daily grid size {grid_size} (31x31). File may be corrupted.")
                logger.error(error_msg)
                raise ValueError(error_msg)
                
            num_days = total_elements // grid_size
            
            # Reshape array to 3D: (days, rows, cols)
            reshaped_data = data_flat.reshape((num_days, rows, cols))
            
            logger.info(f"Dataset loaded. Type: {parameter.title()}, Size: {total_elements * 4} bytes, "
                        f"Dimensions: {num_days} days x {rows} rows x {cols} cols.")
            
            # Construct relative path safely (handles different drives on Windows)
            try:
                rel_path = os.path.relpath(file_path).replace("\\", "/")
            except ValueError:
                rel_path = os.path.abspath(file_path).replace("\\", "/")
            
            return TemperatureDataset(
                filename=filename,
                relative_path=rel_path,
                parameter=parameter,
                year=year,
                data=reshaped_data,
                rows=rows,
                cols=cols,
                days=num_days
            )
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            error_msg = f"Failed to parse binary GRD dataset '{file_path}': {str(e)}"
            logger.error(error_msg)
            raise IOError(error_msg)

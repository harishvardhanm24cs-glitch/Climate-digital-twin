import os
import json
import logging
from typing import Dict, Any, List, Union
import xarray as xr
import numpy as np
from data_pipeline.ingestion.temperature_loader import TemperatureDataset

logger = logging.getLogger("climate_data_pipeline")

class MetadataExtractor:
    """
    Handles automatic extraction of metadata from climate datasets (Rainfall NetCDF and Temperature GRD)
    and serializes the consolidated metadata records to docs/dataset_metadata.json.
    """

    @staticmethod
    def extract_metadata(dataset: Union[xr.Dataset, TemperatureDataset], filepath: str) -> Dict[str, Any]:
        """
        Extracts spatial resolution, dimensions, variable metadata, and missing values counts.
        """
        filename = os.path.basename(filepath)
        
        # 1. Handle NetCDF xarray Dataset (Rainfall)
        if isinstance(dataset, xr.Dataset):
            dims = dict(dataset.sizes)
            vars_list = list(dataset.data_vars.keys())
            coords = list(dataset.coords.keys())
            
            # Spatial Resolution calculations
            lat_res, lon_res = 0.25, 0.25  # default
            if "LATITUDE" in dataset.coords and len(dataset["LATITUDE"]) > 1:
                lat_res = abs(float(dataset["LATITUDE"][1] - dataset["LATITUDE"][0]))
            if "LONGITUDE" in dataset.coords and len(dataset["LONGITUDE"]) > 1:
                lon_res = abs(float(dataset["LONGITUDE"][1] - dataset["LONGITUDE"][0]))
                
            num_rows = dims.get("LATITUDE", dims.get("latitude", 0))
            num_cols = dims.get("LONGITUDE", dims.get("longitude", 0))
            
            # Count NaN missing values in primary variables
            nan_count = 0
            for var in dataset.data_vars:
                val_arr = dataset[var].values
                nan_count += int(np.isnan(val_arr).sum())
                
            metadata = {
                "filename": filename,
                "dataset_type": "Rainfall",
                "number_of_rows": int(num_rows),
                "number_of_columns": int(num_cols),
                "spatial_resolution": f"{lat_res:.2f} deg x {lon_res:.2f} deg",
                "temporal_resolution": "Daily",
                "coordinate_system": "EPSG:4326 (WGS 84 Geographic)",
                "variables": vars_list,
                "dimensions": dims,
                "missing_values": nan_count
            }
            
        # 2. Handle Binary Temperature Dataset
        elif isinstance(dataset, TemperatureDataset):
            # Parse parameters labels
            dataset_type = "Max Temperature" if dataset.parameter == "max_temperature" else "Min Temperature"
            
            # Count NoData sentinels (values >= 99.0)
            nodata_count = int(np.sum(dataset.data >= 99.0))
            
            metadata = {
                "filename": dataset.filename,
                "dataset_type": dataset_type,
                "number_of_rows": int(dataset.rows),
                "number_of_columns": int(dataset.cols),
                "spatial_resolution": f"{dataset.cell_resolution:.2f} deg x {dataset.cell_resolution:.2f} deg",
                "temporal_resolution": "Daily",
                "coordinate_system": dataset.crs,
                "variables": [dataset.parameter],
                "dimensions": {
                    "days": int(dataset.days),
                    "rows": int(dataset.rows),
                    "cols": int(dataset.cols)
                },
                "missing_values": nodata_count
            }
            
        else:
            raise TypeError("MetadataExtractor: Unsupported dataset type for extraction.")
            
        logger.info(f"MetadataExtractor: Metadata extracted successfully for '{filename}'")
        return metadata

    @staticmethod
    def save_metadata(metadata_list: List[Dict[str, Any]], output_path: str):
        """
        Writes the list of extracted metadata records to the target JSON output path.
        """
        # Ensure output folder exists
        out_dir = os.path.dirname(output_path)
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)
            
        # Convert dictionary to lists if matching structure
        consolidated = {meta["filename"]: meta for meta in metadata_list}
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(consolidated, f, indent=2)
            
        logger.info(f"MetadataExtractor: Consolidated metadata saved to '{output_path}'")

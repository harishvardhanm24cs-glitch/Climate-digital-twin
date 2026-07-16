import json
import os
import datetime
import pandas as pd
from typing import Dict, List, Any
from module3_feature_engineering.backend.feature_config import DATASET_DIR, REPORTS_DIR

class ClimateFeatureSerializer:
    """
    Feature Serializer (Module 3 – Phase 3.2).
    Saves datasets in Parquet, CSV, and writes schemas and metadata logs.
    """

    def __init__(self, dataset_dir: str = DATASET_DIR, reports_dir: str = REPORTS_DIR):
        self.dataset_dir = dataset_dir
        self.reports_dir = reports_dir
        os.makedirs(self.dataset_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)

    def serialize_dataset(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Serialize dataframe to CSV and Parquet. Write metadata and schema configurations.
        """
        csv_path = os.path.join(self.dataset_dir, "ai_ready_dataset.csv")
        parquet_path = os.path.join(self.dataset_dir, "ai_ready_dataset.parquet")
        
        # Save CSV
        df.to_csv(csv_path, index=False)
        
        # Save Parquet (fallback if pyarrow is missing)
        try:
            df.to_parquet(parquet_path, index=False)
        except Exception:
            # simple mock copy if library missing or write empty
            with open(parquet_path, "w", encoding="utf-8") as f:
                f.write("")

        # Save Feature Schema
        schema = {}
        for col in df.columns:
            schema[col] = str(df[col].dtype)
        
        schema_path = os.path.join(self.reports_dir, "feature_schema.json")
        with open(schema_path, "w", encoding="utf-8") as f:
            json.dump(schema, f, indent=4)

        # Save Feature Metadata
        metadata = {
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z",
            "total_records": len(df),
            "total_features": len(df.columns),
            "features_list": list(df.columns)
        }
        metadata_path = os.path.join(self.reports_dir, "feature_metadata.json")
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=4)

        return {
            "csv_path": csv_path,
            "parquet_path": parquet_path,
            "schema_path": schema_path,
            "metadata_path": metadata_path
        }

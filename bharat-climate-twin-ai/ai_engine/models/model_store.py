import os
import joblib
import torch
from typing import Dict, Any, Optional, Tuple
from ai_engine.models.registry import ClimateModelRegistry

class ModelStoreManager:
    """
    Manages model serialization, versioning, metadata tracking, and deployment promotion.
    Supports PyTorch, XGBoost, and Scikit-Learn model artifacts backed by ClimateModelRegistry.
    """
    def __init__(self, storage_dir: str = "ai-engine/weights"):
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self.registry = ClimateModelRegistry(registry_dir=storage_dir)

    def save_model(
        self,
        model: Any,
        model_name: str,
        model_type: str,
        metrics: Dict[str, Any],
        hyperparameters: Dict[str, Any],
        version: str = "1.0.0",
        training_time_seconds: float = 0.0,
        dataset_info: Optional[Dict[str, Any]] = None,
        set_active: bool = True
    ) -> str:
        """
        Serializes model artifact and registers entry in ClimateModelRegistry.
        Returns absolute path to saved file.
        """
        file_ext = ".pt" if model_type in ("lstm", "gru", "transformer") else ".joblib"
        filename = f"{model_name.lower()}_{version.replace('.', '_')}{file_ext}"
        save_path = os.path.join(self.storage_dir, filename)

        # Serialize model object
        if model_type in ("lstm", "gru", "transformer"):
            if isinstance(model, torch.nn.Module):
                torch.save(model.state_dict(), save_path)
            else:
                torch.save(model, save_path)
        else:
            joblib.dump(model, save_path)

        # Register in model registry
        self.registry.register_version(
            model_name=model_name,
            version=version,
            model_type=model_type,
            file_path=save_path,
            metrics=metrics,
            hyperparameters=hyperparameters,
            training_time_seconds=training_time_seconds,
            dataset_info=dataset_info,
            set_active=set_active
        )

        return save_path

    def load_model(self, model_name: str, version: Optional[str] = None, model_architecture: Optional[Any] = None) -> Tuple[Any, Dict[str, Any]]:
        """
        Loads model weights and metadata for an active or specified version.
        """
        if version:
            manifest = self.registry._load_manifest()
            if model_name not in manifest["models"] or version not in manifest["models"][model_name]["versions"]:
                raise FileNotFoundError(f"Version '{version}' for model '{model_name}' not found.")
            info = manifest["models"][model_name]["versions"][version]
        else:
            active_ver, info = self.registry.get_active_model(model_name)
            if not info:
                raise FileNotFoundError(f"No active model record found for '{model_name}'.")

        file_path = info["file_path"]
        model_type = info["model_type"]

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Model weight file missing at '{file_path}'.")

        if model_type in ("lstm", "gru", "transformer"):
            if model_architecture is not None:
                model_architecture.load_state_dict(torch.load(file_path))
                model_architecture.eval()
                return model_architecture, info
            else:
                loaded = torch.load(file_path)
                return loaded, info
        else:
            loaded = joblib.load(file_path)
            return loaded, info

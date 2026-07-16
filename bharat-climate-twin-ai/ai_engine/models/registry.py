import os
import json
import hashlib
import datetime
from typing import Dict, Any, List, Optional, Tuple

class ClimateModelRegistry:
    """
    Central Governance Registry for Climate Forecasting Models.
    Tracks model versions, metrics, training dataset provenance, hyperparameters, training execution time,
    active deployment pointers, top-performing models, and operational rollback mechanisms.
    """
    def __init__(self, registry_dir: str = "ai-engine/weights"):
        self.registry_dir = registry_dir
        os.makedirs(self.registry_dir, exist_ok=True)
        self.manifest_path = os.path.join(self.registry_dir, "registry_manifest.json")

    @staticmethod
    def compute_dataset_hash(file_path: str) -> str:
        """Computes SHA256 checksum of the training dataset file."""
        if not os.path.exists(file_path):
            return "unknown_hash"
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()[:16]

    def _load_manifest(self) -> Dict[str, Any]:
        """Loads manifest JSON from disk."""
        if not os.path.exists(self.manifest_path):
            return {"models": {}, "active_pointers": {}}
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"models": {}, "active_pointers": {}}

    def _save_manifest(self, manifest: Dict[str, Any]):
        """Persists manifest JSON to disk."""
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=4)

    def register_version(
        self,
        model_name: str,
        version: str,
        model_type: str,
        file_path: str,
        metrics: Dict[str, Any],
        hyperparameters: Dict[str, Any],
        training_time_seconds: float,
        dataset_info: Optional[Dict[str, Any]] = None,
        set_active: bool = False
    ) -> Dict[str, Any]:
        """
        Registers a new model version entry in the registry manifest.
        """
        manifest = self._load_manifest()
        if model_name not in manifest["models"]:
            manifest["models"][model_name] = {"versions": {}}

        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        
        # Prepare provenance record
        version_entry = {
            "version": version,
            "model_name": model_name,
            "model_type": model_type,
            "file_path": file_path,
            "registered_at": timestamp,
            "metrics": metrics,
            "hyperparameters": hyperparameters,
            "training_time_seconds": round(float(training_time_seconds), 3),
            "dataset_info": dataset_info or {
                "dataset_path": "climate_features.csv",
                "dataset_hash": "unknown_hash",
                "num_samples": 0
            },
            "history": [f"Registered at {timestamp}"]
        }

        manifest["models"][model_name]["versions"][version] = version_entry

        # Auto-set active if requested or if no active pointer exists
        if set_active or model_name not in manifest["active_pointers"]:
            prev_active = manifest["active_pointers"].get(model_name)
            manifest["active_pointers"][model_name] = version
            version_entry["history"].append(f"Promoted to ACTIVE (Previous: {prev_active})")

        self._save_manifest(manifest)
        return version_entry

    def set_active_model(self, model_name: str, version: str) -> Dict[str, Any]:
        """Promotes a specific model version to ACTIVE status for serving inference."""
        manifest = self._load_manifest()
        if model_name not in manifest["models"] or version not in manifest["models"][model_name]["versions"]:
            raise ValueError(f"Version '{version}' for model '{model_name}' not found in registry.")

        prev_active = manifest["active_pointers"].get(model_name)
        manifest["active_pointers"][model_name] = version
        
        entry = manifest["models"][model_name]["versions"][version]
        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        entry["history"].append(f"Manually set to ACTIVE at {timestamp} (Previous: {prev_active})")
        
        self._save_manifest(manifest)
        return entry

    def get_active_model(self, model_name: str) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
        """Returns active model version string and metadata entry."""
        manifest = self._load_manifest()
        active_ver = manifest["active_pointers"].get(model_name)
        if not active_ver or model_name not in manifest["models"]:
            return None, None
        
        entry = manifest["models"][model_name]["versions"].get(active_ver)
        return active_ver, entry

    def get_best_model(self, model_name: str, metric: str = "rmse", mode: str = "min") -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
        """
        Discovers and returns the top-performing model version based on specified evaluation metric.
        """
        manifest = self._load_manifest()
        if model_name not in manifest["models"]:
            return None, None

        versions = manifest["models"][model_name]["versions"]
        if not versions:
            return None, None

        best_ver = None
        best_score = float("inf") if mode == "min" else float("-inf")

        for ver, info in versions.items():
            metrics = info.get("metrics", {})
            score = metrics.get(metric)
            if score is None:
                continue

            if mode == "min" and score < best_score:
                best_score = score
                best_ver = ver
            elif mode == "max" and score > best_score:
                best_score = score
                best_ver = ver

        if best_ver is None:
            # Fallback to latest registered version
            best_ver = list(versions.keys())[-1]

        return best_ver, versions[best_ver]

    def rollback(self, model_name: str, target_version: Optional[str] = None) -> Dict[str, Any]:
        """
        Reverts active model pointer to a previous target version or the previous active version in history.
        """
        manifest = self._load_manifest()
        if model_name not in manifest["models"]:
            raise ValueError(f"Model '{model_name}' not found in registry.")

        current_active = manifest["active_pointers"].get(model_name)
        versions = list(manifest["models"][model_name]["versions"].keys())

        if target_version:
            if target_version not in versions:
                raise ValueError(f"Target rollback version '{target_version}' does not exist.")
            new_active = target_version
        else:
            # Roll back to previous version in list
            if current_active in versions:
                curr_idx = versions.index(current_active)
                if curr_idx > 0:
                    new_active = versions[curr_idx - 1]
                else:
                    new_active = versions[0]
            else:
                new_active = versions[0]

        manifest["active_pointers"][model_name] = new_active
        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        manifest["models"][model_name]["versions"][new_active]["history"].append(
            f"ROLLED BACK to ACTIVE at {timestamp} (Demoted: {current_active})"
        )

        self._save_manifest(manifest)
        return manifest["models"][model_name]["versions"][new_active]

    def list_versions(self, model_name: str) -> List[Dict[str, Any]]:
        """Lists all registered versions and metadata for a given model."""
        manifest = self._load_manifest()
        if model_name not in manifest["models"]:
            return []
        active_ver = manifest["active_pointers"].get(model_name)
        
        result = []
        for ver, info in manifest["models"][model_name]["versions"].items():
            info_copy = dict(info)
            info_copy["is_active"] = (ver == active_ver)
            result.append(info_copy)
        return result

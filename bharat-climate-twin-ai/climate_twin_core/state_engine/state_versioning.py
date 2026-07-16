class StateVersioningEngine:
    """
    State Versioning Engine (Module 2 - Phase 2.1).
    Manages semantic version increments (e.g. v1.0.0 -> v1.0.1) when grid cell states are updated.
    """
    @staticmethod
    def increment_version(current_version: str) -> str:
        try:
            parts = current_version.lstrip("v").split(".")
            if len(parts) == 3:
                major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
                return f"v{major}.{minor}.{patch + 1}"
            return f"{current_version}.1"
        except Exception:
            return "v1.0.1"

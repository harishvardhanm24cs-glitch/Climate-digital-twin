import datetime
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass
class SourceMetadata:
    source_key: str
    name: str
    type: str
    resolution: str
    coverage: str
    status: str
    endpoint: str
    file_count: int
    enabled: bool
    last_updated: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat() + "Z")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_key": self.source_key,
            "name": self.name,
            "type": self.type,
            "resolution": self.resolution,
            "coverage": self.coverage,
            "status": self.status,
            "endpoint": self.endpoint,
            "file_count": self.file_count,
            "enabled": self.enabled,
            "last_updated": self.last_updated
        }

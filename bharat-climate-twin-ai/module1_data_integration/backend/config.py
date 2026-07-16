import os
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class DataSourceConfig:
    """
    Configuration management for Module 1 - National Climate Data Source Manager.
    Houses endpoint URLs, health check timeouts, and metadata defaults for IMD, INSAT, MOSDAC, Bhuvan, and NICES.
    """
    version: str = "1.1.0"
    health_check_timeout: float = 3.0
    
    # Official National Data Sources Configuration
    sources_config: Dict[str, Dict[str, Any]] = field(default_factory=lambda: {
        "IMD": {
            "name": "India Meteorological Department (IMD)",
            "type": "Gridded Precipitation & Temperature",
            "resolution": "0.25° x 0.25° Mesh Grid",
            "coverage": "All India & Coastal Waters",
            "status": "CONNECTED",
            "endpoint": "https://mausam.imd.gov.in/api/grid",
            "file_count": 1420,
            "enabled": True
        },
        "INSAT": {
            "name": "INSAT-3D/3DR Earth Observation Satellites",
            "type": "Multi-Spectral Satellite Telemetry",
            "resolution": "1 km Thermal / 4 km Infrared",
            "coverage": "Indian Ocean Region & Subcontinent",
            "status": "CONNECTED",
            "endpoint": "https://mosdac.gov.in/api/insat3d",
            "file_count": 890,
            "enabled": True
        },
        "MOSDAC": {
            "name": "Meteorological & Oceanographic Satellite Data Archival Centre",
            "type": "Sea Surface Temperature & SCATSAT Ocean Winds",
            "resolution": "0.1° Oceanic Grid",
            "coverage": "Indian Ocean & Arabian Sea",
            "status": "WAITING",
            "endpoint": "https://mosdac.gov.in/data/archive",
            "file_count": 410,
            "enabled": True
        },
        "Bhuvan": {
            "name": "ISRO Bhuvan Geo-Spatial Platform",
            "type": "LULC, Geomorphology & Soil Texture",
            "resolution": "Vector & 30m Raster",
            "coverage": "National Boundaries",
            "status": "NOT_CONFIGURED",
            "endpoint": "https://bhuvan.nrsc.gov.in/wms",
            "file_count": 0,
            "enabled": False
        },
        "NICES": {
            "name": "National Information System for Climate & Environment Studies",
            "type": "Essential Climate Variables (ECVs)",
            "resolution": "Variable Spatial Products",
            "coverage": "South Asia",
            "status": "FUTURE_INTEGRATION",
            "endpoint": "https://nices.nrsc.gov.in",
            "file_count": 0,
            "enabled": False
        }
    })

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": self.version,
            "health_check_timeout": self.health_check_timeout,
            "sources_count": len(self.sources_config)
        }

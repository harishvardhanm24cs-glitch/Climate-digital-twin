import logging
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger("climate_database")

class StateSnapshot:
    """
    Represents a grid cell's climate state snapshot at a specific point in time.
    Provides automated dynamic status evaluation and helper methods for delta comparisons.
    """
    def __init__(
        self,
        grid_id: str,
        timestamp: datetime,
        rainfall: float,
        max_temperature: float,
        min_temperature: float,
        risk_score: float,
        status: Optional[str] = None,
        last_updated: Optional[datetime] = None,
        version: int = 1
    ):
        self.grid_id = grid_id
        self.timestamp = timestamp
        self.rainfall = rainfall
        self.max_temperature = max_temperature
        self.min_temperature = min_temperature
        self.risk_score = risk_score
        
        # Calculate dynamic status if not explicitly provided
        self.status = status or self.calculate_status()
        self.last_updated = last_updated or datetime.now(timezone.utc).replace(tzinfo=None)
        self.version = version

    def calculate_status(self) -> str:
        """
        Determines the alert/warning state based on environmental thresholds.
        """
        risk = self.risk_score if self.risk_score is not None else 0.0
        max_t = self.max_temperature if self.max_temperature is not None else 0.0
        rain = self.rainfall if self.rainfall is not None else 0.0

        # CRITICAL thresholds
        if risk >= 4.0 or max_t >= 45.0:
            return "CRITICAL"
        
        # WARNING thresholds
        if risk >= 2.0 or max_t >= 40.0 or rain >= 150.0:
            return "WARNING"
            
        return "NORMAL"

    def has_changes(self, other: 'StateSnapshot') -> bool:
        """
        Checks if the meteorological parameters differ from another snapshot.
        """
        if self.grid_id != other.grid_id:
            return True
            
        # Float comparisons with small tolerance to prevent float imprecision noise
        epsilon = 1e-5
        
        def diff(v1, v2):
            if v1 is None and v2 is None:
                return False
            if v1 is None or v2 is None:
                return True
            return abs(v1 - v2) > epsilon

        return (
            diff(self.rainfall, other.rainfall) or
            diff(self.max_temperature, other.max_temperature) or
            diff(self.min_temperature, other.min_temperature) or
            diff(self.risk_score, other.risk_score)
        )

    def clone_with_update(
        self,
        rainfall: Optional[float] = None,
        max_temperature: Optional[float] = None,
        min_temperature: Optional[float] = None,
        risk_score: Optional[float] = None,
        timestamp: Optional[datetime] = None
    ) -> 'StateSnapshot':
        """
        Creates a new version of the snapshot with updated fields, incrementing the version counter if changes occur.
        """
        new_rf = rainfall if rainfall is not None else self.rainfall
        new_max_t = max_temperature if max_temperature is not None else self.max_temperature
        new_min_t = min_temperature if min_temperature is not None else self.min_temperature
        new_risk = risk_score if risk_score is not None else self.risk_score
        new_ts = timestamp if timestamp is not None else self.timestamp
        
        # Determine if anything changed
        temp_snap = StateSnapshot(
            grid_id=self.grid_id,
            timestamp=new_ts,
            rainfall=new_rf,
            max_temperature=new_max_t,
            min_temperature=new_min_t,
            risk_score=new_risk
        )
        
        if self.has_changes(temp_snap):
            return StateSnapshot(
                grid_id=self.grid_id,
                timestamp=new_ts,
                rainfall=new_rf,
                max_temperature=new_max_t,
                min_temperature=new_min_t,
                risk_score=new_risk,
                version=self.version + 1,
                last_updated=datetime.now(timezone.utc).replace(tzinfo=None)
            )
        else:
            # If no actual data changes, return copy keeping same version but updating timestamp/last_updated
            return StateSnapshot(
                grid_id=self.grid_id,
                timestamp=new_ts,
                rainfall=new_rf,
                max_temperature=new_max_t,
                min_temperature=new_min_t,
                risk_score=new_risk,
                version=self.version,
                last_updated=datetime.now(timezone.utc).replace(tzinfo=None)
            )

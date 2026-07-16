import time
import datetime
from enum import Enum
from typing import Dict, Any, Optional, List, Callable
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("state_replay")


class PlaybackState(Enum):
    PLAYING = "PLAYING"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"


class StateReplayController:
    """
    State Replay Controller (Module 2 – Phase 2.4).
    Controls a simulated real-time playback session of historical digital twin states.
    Allows controlling play/pause state, speed (step duration), stepping, and date boundaries.
    """

    def __init__(
        self,
        timeline_manager: TimelineManager,
        start_date: datetime.date,
        end_date: datetime.date,
        speed_seconds: float = 1.0
    ):
        self.timeline_manager = timeline_manager
        self.start_date = start_date
        self.end_date = end_date
        self.current_date = start_date
        self.speed = speed_seconds
        self.status = PlaybackState.PAUSED
        self.step_unit = "days"
        self._on_tick_callbacks: List[Callable[[datetime.date, List[Any]], None]] = []

    def register_on_tick(self, callback: Callable[[datetime.date, List[Any]], None]) -> None:
        """Register a callback to invoke whenever the playback ticks to a new date."""
        self._on_tick_callbacks.append(callback)

    def play(self) -> None:
        """Set state to PLAYING."""
        if self.status != PlaybackState.PLAYING:
            self.status = PlaybackState.PLAYING
            logger.info(f"Playback started from {self.current_date}")

    def pause(self) -> None:
        """Set state to PAUSED."""
        if self.status == PlaybackState.PLAYING:
            self.status = PlaybackState.PAUSED
            logger.info(f"Playback paused at {self.current_date}")

    def stop(self) -> None:
        """Reset playback to start date and set state to STOPPED."""
        self.status = PlaybackState.STOPPED
        self.current_date = self.start_date
        logger.info(f"Playback stopped and reset to {self.start_date}")

    def set_speed(self, speed_seconds: float) -> None:
        """Update playback speed (time delay in seconds between steps)."""
        self.speed = max(0.1, speed_seconds)
        logger.info(f"Playback speed set to {self.speed}s per step")

    def step_forward(self) -> Optional[datetime.date]:
        """Manually advance playback by one step unit (day/week/month)."""
        next_date, states = self.timeline_manager.time_navigation(self.current_date, 1, self.step_unit)
        if next_date <= self.end_date:
            self.current_date = next_date
            self._trigger_tick(states)
            return self.current_date
        else:
            logger.info("Reached end of timeline.")
            self.pause()
            return None

    def step_backward(self) -> Optional[datetime.date]:
        """Manually retract playback by one step unit."""
        prev_date, states = self.timeline_manager.time_navigation(self.current_date, -1, self.step_unit)
        if prev_date >= self.start_date:
            self.current_date = prev_date
            self._trigger_tick(states)
            return self.current_date
        else:
            logger.info("Reached start of timeline.")
            return None

    def seek(self, target_date: datetime.date) -> List[Any]:
        """Jump directly to a specific date, reconstructing its state."""
        if not (self.start_date <= target_date <= self.end_date):
            raise ValueError(f"Date {target_date} outside boundary [{self.start_date}, {self.end_date}]")
        self.current_date = target_date
        states = self.timeline_manager.reconstruct_state(target_date)
        self._trigger_tick(states)
        return states

    def tick_once(self) -> bool:
        """
        Advance one step if playing.
        Returns True if advanced successfully, False if paused or at end.
        """
        if self.status != PlaybackState.PLAYING:
            return False
        res = self.step_forward()
        return res is not None

    def _trigger_tick(self, states: List[Any]) -> None:
        for cb in self._on_tick_callbacks:
            try:
                cb(self.current_date, states)
            except Exception as e:
                logger.error(f"Error in playback tick callback: {e}")

    def get_summary(self) -> Dict[str, Any]:
        return {
            "current_date": self.current_date.isoformat(),
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "status": self.status.value,
            "speed_seconds": self.speed,
            "step_unit": self.step_unit
        }

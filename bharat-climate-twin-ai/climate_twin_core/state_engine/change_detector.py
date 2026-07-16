import datetime
from dataclasses import dataclass
from typing import Dict, List, Tuple
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("change_detector")

@dataclass
class ChangeSet:
    """
    Classified delta between incoming observations and the current Digital Twin state.
    """
    added: List[StateSnapshot]       # New grids not yet in Digital Twin
    updated: List[Tuple[StateSnapshot, StateSnapshot]]  # (existing, incoming)
    unchanged: List[StateSnapshot]   # Grids with identical values
    removed: List[StateSnapshot]     # Grids in Twin but absent from new batch

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.updated or self.removed)

    def summary(self) -> Dict:
        return {
            "added": len(self.added),
            "updated": len(self.updated),
            "unchanged": len(self.unchanged),
            "removed": len(self.removed),
            "has_changes": self.has_changes
        }


class ChangeDetector:
    """
    Change Detector (Module 2 – Phase 2.3).
    Performs efficient set-difference and value-delta comparisons between
    incoming Climate Repository observations and the live Digital Twin state.
    Only changed grid cells are flagged for synchronization — unchanged cells
    are skipped to minimise update overhead.
    """

    def detect(
        self,
        current_states: Dict[str, StateSnapshot],
        incoming: Dict[str, StateSnapshot]
    ) -> ChangeSet:
        """
        Compare current Digital Twin state map against incoming observations.
        Returns a ChangeSet with classified additions, updates, unchanged, and removals.
        """
        logger.info(
            f"Detecting changes: {len(current_states)} current states vs "
            f"{len(incoming)} incoming observations..."
        )

        added: List[StateSnapshot] = []
        updated: List[Tuple[StateSnapshot, StateSnapshot]] = []
        unchanged: List[StateSnapshot] = []

        for grid_id, new_snap in incoming.items():
            if grid_id not in current_states:
                added.append(new_snap)
                logger.debug(f"  [+] New grid: {grid_id}")
            else:
                existing = current_states[grid_id]
                if existing.has_changes(new_snap):
                    updated.append((existing, new_snap))
                    logger.debug(f"  [~] Changed: {grid_id}")
                else:
                    unchanged.append(existing)

        removed = [
            snap for grid_id, snap in current_states.items()
            if grid_id not in incoming
        ]
        for snap in removed:
            logger.debug(f"  [-] Removed: {snap.grid_id}")

        cs = ChangeSet(added=added, updated=updated, unchanged=unchanged, removed=removed)
        logger.info(
            f"Change detection complete — "
            f"Added: {len(added)}, Updated: {len(updated)}, "
            f"Unchanged: {len(unchanged)}, Removed: {len(removed)}"
        )
        return cs

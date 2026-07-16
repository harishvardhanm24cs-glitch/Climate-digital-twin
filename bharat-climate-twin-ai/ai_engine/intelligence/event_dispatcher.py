from typing import Dict, Any, List, Callable
from ai_engine.intelligence.intelligence_logger import get_intelligence_logger

logger = get_intelligence_logger("event_dispatcher")

class EventTypes:
    NEW_STATE = "NEW_STATE"
    STATE_UPDATED = "STATE_UPDATED"
    PREDICTION_REQUESTED = "PREDICTION_REQUESTED"
    SIMULATION_REQUESTED = "SIMULATION_REQUESTED"
    ALERT_GENERATED = "ALERT_GENERATED"

class EventDispatcher:
    """
    Publish-Subscribe Event Dispatcher for Climate Intelligence Architecture.
    Dispatches lifecycle events to registered AI modules, prediction services, and simulation sandboxes.
    """
    def __init__(self):
        self._listeners: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {
            EventTypes.NEW_STATE: [],
            EventTypes.STATE_UPDATED: [],
            EventTypes.PREDICTION_REQUESTED: [],
            EventTypes.SIMULATION_REQUESTED: [],
            EventTypes.ALERT_GENERATED: []
        }

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Subscribes a listener callback to a specific event type."""
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        if callback not in self._listeners[event_type]:
            self._listeners[event_type].append(callback)
            cb_name = getattr(callback, "__name__", str(callback))
            logger.info(f"Subscribed listener {cb_name} to event: {event_type}")

    def unsubscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Unsubscribes a listener callback from a specific event type."""
        if event_type in self._listeners and callback in self._listeners[event_type]:
            self._listeners[event_type].remove(callback)
            cb_name = getattr(callback, "__name__", str(callback))
            logger.info(f"Unsubscribed listener {cb_name} from event: {event_type}")

    def dispatch(self, event_type: str, payload: Dict[str, Any]) -> int:
        """
        Dispatches an event payload to all registered subscriber callbacks.
        Returns the count of notified subscribers.
        """
        listeners = self._listeners.get(event_type, [])
        logger.info(f"Dispatching event [{event_type}] to {len(listeners)} subscriber(s).")
        for callback in listeners:
            try:
                callback(payload)
            except Exception as e:
                cb_name = getattr(callback, "__name__", str(callback))
                logger.error(f"Error executing event listener {cb_name} for {event_type}: {str(e)}")
        return len(listeners)

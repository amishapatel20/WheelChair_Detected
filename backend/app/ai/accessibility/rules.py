from dataclasses import dataclass
from typing import Callable

from app.models.entities import Severity


@dataclass(frozen=True)
class EventRule:
    name: str
    predicate: Callable[[dict], bool]
    event_type: str
    severity: Severity


class EventDetector:
    """Configurable rule engine translating scene metadata to domain events."""

    def __init__(self, rules: list[EventRule]) -> None:
        self.rules = rules

    def evaluate(self, scene: dict) -> list[dict]:
        return [{"event_type": rule.event_type, "severity": rule.severity, "metadata": scene}
                for rule in self.rules if rule.predicate(scene)]


DEFAULT_RULES = [
    EventRule("wheelchair-boarding", lambda scene: bool(scene.get("wheelchair") and scene.get("near_door") and scene.get("door_open")), "WHEELCHAIR_BOARDING", Severity.MEDIUM),
    EventRule("blocked-zone", lambda scene: bool(scene.get("zone_occupied") and not scene.get("wheelchair")), "ACCESSIBILITY_ZONE_BLOCKED", Severity.MEDIUM),
    EventRule("ramp-request", lambda scene: bool(scene.get("wheelchair") and not scene.get("ramp_deployed")), "RAMP_REQUIRED", Severity.MEDIUM),
]


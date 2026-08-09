import json
from pathlib import Path
from typing import Protocol

from rampguard.domain import AssistanceEvent


class AlertSink(Protocol):
    def send(self, event: AssistanceEvent) -> None:
        """Deliver an assistance event or persist it for a future integration."""


class JsonlEventLog:
    """Durable local software log; the hardware/GSM team can replay this queue later."""

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def send(self, event: AssistanceEvent) -> None:
        with self.log_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event.to_dict()) + "\n")


class SimulatedSmsAlert:
    """Demo-only SMS boundary. It never sends a real message."""

    def __init__(self, recipient: str) -> None:
        self.recipient = recipient
        self.sent_events: list[AssistanceEvent] = []

    def send(self, event: AssistanceEvent) -> None:
        self.sent_events.append(event)
        print(f"DEMO SMS to {self.recipient}: {event.event_type.value} at {event.shelter_id}")


class CompositeAlertSink:
    def __init__(self, *sinks: AlertSink) -> None:
        self._sinks = sinks

    def send(self, event: AssistanceEvent) -> None:
        for sink in self._sinks:
            sink.send(event)


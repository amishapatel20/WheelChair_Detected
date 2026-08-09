from datetime import datetime, timezone
from typing import Callable

from rampguard.alerts import AlertSink
from rampguard.domain import Detection
from rampguard.monitor import RampZoneMonitor
from rampguard.tracker import IoUTracker


class RampGuardService:
    """Coordinates detector output, tracking, rule evaluation, and alert delivery."""

    def __init__(self, tracker: IoUTracker, monitor: RampZoneMonitor, alerts: AlertSink) -> None:
        self.tracker = tracker
        self.monitor = monitor
        self.alerts = alerts

    def process_detections(
        self,
        detections: list[Detection],
        frame_size: tuple[int, int],
        timestamp: datetime | None = None,
    ) -> list[dict]:
        tracks = self.tracker.update(detections)
        events = self.monitor.update(tracks, frame_size, timestamp or datetime.now(timezone.utc))
        for event in events:
            self.alerts.send(event)
        return [event.to_dict() for event in events]


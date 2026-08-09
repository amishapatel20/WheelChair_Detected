"""Run a declared simulated dwell scenario; no camera or hardware evidence is implied."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

from rampguard.alerts import CompositeAlertSink, JsonlEventLog, SimulatedSmsAlert
from rampguard.domain import BoundingBox, Detection, RampZone
from rampguard.monitor import RampZoneMonitor
from rampguard.service import RampGuardService
from rampguard.tracker import IoUTracker


def main() -> None:
    service = RampGuardService(
        IoUTracker(),
        RampZoneMonitor("SHELTER-DEMO-001", "RAMP-CAMERA-01", RampZone(.25, .35, .75, .95), dwell_threshold_seconds=45),
        CompositeAlertSink(JsonlEventLog(Path("rampguard/data/events.jsonl")), SimulatedSmsAlert("DEMO_ONLY")),
    )
    start = datetime.now(timezone.utc)
    detection = Detection("wheelchair", .91, BoundingBox(300, 280, 500, 580))
    print("DEMO / SIMULATED DETECTION STREAM: stationary wheelchair in configured ramp zone.")
    for seconds in (0, 20, 46):
        events = service.process_detections([detection], (860, 640), start + timedelta(seconds=seconds))
        print(f"t={seconds}s events={events}")


if __name__ == "__main__":
    main()

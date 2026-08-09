from datetime import datetime, timedelta, timezone
import json
from unittest.mock import MagicMock, patch

from rampguard.alerts import SimulatedSmsAlert
from rampguard.domain import BoundingBox, Detection, RampZone
from rampguard.monitor import RampZoneMonitor
from rampguard.service import RampGuardService
from rampguard.tracker import IoUTracker
from rampguard.video_runner import publish_events


def wheelchair() -> Detection:
    return Detection("wheelchair", .9, BoundingBox(300, 250, 500, 550))


def test_prolonged_low_motion_dwell_creates_one_assistance_event() -> None:
    alerts = SimulatedSmsAlert("test")
    service = RampGuardService(
        IoUTracker(),
        RampZoneMonitor("shelter-1", "camera-1", RampZone(.2, .2, .8, .95), dwell_threshold_seconds=30),
        alerts,
    )
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert service.process_detections([wheelchair()], (860, 640), start) == []
    events = service.process_detections([wheelchair()], (860, 640), start + timedelta(seconds=31))
    assert len(events) == 1
    assert events[0]["event_type"] == "RAMP_ASSISTANCE_MAY_BE_NEEDED"
    assert service.process_detections([wheelchair()], (860, 640), start + timedelta(seconds=40)) == []
    assert len(alerts.sent_events) == 1


def test_motion_or_zone_exit_resets_dwell_timer() -> None:
    alerts = SimulatedSmsAlert("test")
    service = RampGuardService(
        IoUTracker(),
        RampZoneMonitor("shelter-1", "camera-1", RampZone(.2, .2, .8, .95), dwell_threshold_seconds=30, maximum_motion_pixels=10),
        alerts,
    )
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    service.process_detections([wheelchair()], (860, 640), start)
    moved = Detection("wheelchair", .9, BoundingBox(340, 250, 540, 550))
    assert service.process_detections([moved], (860, 640), start + timedelta(seconds=29)) == []
    assert service.process_detections([moved], (860, 640), start + timedelta(seconds=31)) == []


def test_vision_event_is_published_to_control_center_api() -> None:
    response = MagicMock(status=201)
    with patch("rampguard.video_runner.urlopen") as urlopen:
        urlopen.return_value.__enter__.return_value = response
        publish_events(
            [{"event_type": "RAMP_ASSISTANCE_MAY_BE_NEEDED", "track_id": 4}],
            "http://localhost:8000/",
            "vehicle-1",
        )

    request = urlopen.call_args.args[0]
    assert request.full_url == "http://localhost:8000/api/v1/events"
    assert json.loads(request.data) == {
        "vehicle_id": "vehicle-1",
        "event_type": "RAMP_ASSISTANCE_MAY_BE_NEEDED",
        "severity": "MEDIUM",
        "source": "RAMP_GUARD_VISION",
        "metadata": {"event_type": "RAMP_ASSISTANCE_MAY_BE_NEEDED", "track_id": 4},
    }

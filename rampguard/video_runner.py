"""Run trained detector + tracking + dwell logic on a local camera or video."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import cv2

from rampguard.alerts import CompositeAlertSink, JsonlEventLog, SimulatedSmsAlert
from rampguard.detector import YOLOWheelchairDetector
from rampguard.domain import RampZone
from rampguard.monitor import RampZoneMonitor
from rampguard.service import RampGuardService
from rampguard.tracker import IoUTracker


def publish_events(events: list[dict], api_url: str, vehicle_id: str | None) -> None:
    """Publish vision-only assistance events to the AccessRide control-center API."""
    for event in events:
        payload = {
            "vehicle_id": vehicle_id,
            "event_type": event["event_type"],
            "severity": "MEDIUM",
            "source": "RAMP_GUARD_VISION",
            "metadata": event,
        }
        request = Request(
            f"{api_url.rstrip('/')}/api/v1/events",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=5) as response:
                if response.status != 201:
                    raise RuntimeError(f"Control-center API returned HTTP {response.status}")
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Control-center API rejected the vision event: HTTP {exc.code} {detail}") from exc
        except URLError as exc:
            raise RuntimeError(f"Could not reach the control-center API at {api_url}: {exc.reason}") from exc


def main(model_path: Path, source: str, config_path: Path, display: bool, api_url: str | None, vehicle_id: str | None) -> None:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    zone = RampZone(**config["ramp_zone"])
    detector = YOLOWheelchairDetector(model_path, config["detector_confidence_threshold"])
    service = RampGuardService(
        IoUTracker(),
        RampZoneMonitor(config["shelter_id"], config["camera_id"], zone, config["dwell_threshold_seconds"], config["minimum_zone_overlap"], config["maximum_motion_pixels"]),
        CompositeAlertSink(JsonlEventLog(Path(config["alert_log_path"])), SimulatedSmsAlert("CONFIGURE_GSM_TEAM")),
    )
    capture = cv2.VideoCapture(int(source) if source.isdigit() else source)
    if not capture.isOpened():
        raise RuntimeError(f"Could not open video source: {source}")
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            detections = detector.detect(frame)
            events = service.process_detections(detections, (width, height), datetime.now(timezone.utc))
            if events:
                print(json.dumps(events))
                if api_url:
                    publish_events(events, api_url, vehicle_id)
            if display:
                zone_box = zone.pixel_box(width, height)
                cv2.rectangle(frame, (int(zone_box.x_min), int(zone_box.y_min)), (int(zone_box.x_max), int(zone_box.y_max)), (0, 215, 255), 2)
                for detection in detections:
                    box = detection.box
                    cv2.rectangle(frame, (int(box.x_min), int(box.y_min)), (int(box.x_max), int(box.y_max)), (0, 200, 0), 2)
                    cv2.putText(
                        frame,
                        f"{detection.label} {detection.confidence:.0%}",
                        (int(box.x_min), max(24, int(box.y_min) - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 200, 0),
                        2,
                    )
                status = f"Wheelchairs detected: {len(detections)}"
                cv2.putText(frame, status, (16, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.imshow("RampGuard Vision", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--source", required=True, help="Camera index or local video path")
    parser.add_argument("--config", type=Path, default=Path("rampguard/config.example.json"))
    parser.add_argument("--display", action="store_true")
    parser.add_argument("--api-url", help="Optional AccessRide API base URL, for example http://localhost:8000")
    parser.add_argument("--vehicle-id", help="Optional vehicle ID to associate with control-center alerts")
    args = parser.parse_args()
    main(args.model, args.source, args.config, args.display, args.api_url, args.vehicle_id)

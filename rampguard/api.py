"""Software integration API; physical SMS/GSM delivery remains a hardware-team responsibility."""
from datetime import datetime, timezone
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from rampguard.alerts import JsonlEventLog
from rampguard.domain import BoundingBox, Detection, RampZone
from rampguard.monitor import RampZoneMonitor
from rampguard.service import RampGuardService
from rampguard.tracker import IoUTracker


class BoxPayload(BaseModel):
    x_min: float
    y_min: float
    x_max: float
    y_max: float


class DetectionPayload(BaseModel):
    label: str = Field(pattern="^wheelchair$")
    confidence: float = Field(ge=0, le=1)
    box: BoxPayload


class FramePayload(BaseModel):
    frame_width: int = Field(gt=0)
    frame_height: int = Field(gt=0)
    timestamp: datetime | None = None
    detections: list[DetectionPayload]


class HardwareTelemetryPayload(BaseModel):
    shelter_id: str
    timestamp: datetime
    load_kg: float | None = None
    tof_distance_mm: float | None = None
    imu_vibration_rms: float | None = None
    responder_acknowledged: bool | None = None
    gsm_connected: bool | None = None


def build_service(config_path: Path = Path("rampguard/config.example.json")) -> RampGuardService:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    return RampGuardService(
        IoUTracker(),
        RampZoneMonitor(
            config["shelter_id"],
            config["camera_id"],
            RampZone(**config["ramp_zone"]),
            config["dwell_threshold_seconds"],
            config["minimum_zone_overlap"],
            config["maximum_motion_pixels"],
        ),
        JsonlEventLog(Path(config["alert_log_path"])),
    )


service = build_service()
hardware_log = Path("rampguard/data/hardware_telemetry.jsonl")
app = FastAPI(title="RampGuard Vision API", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "mode": "software-only", "hardware": "not connected", "claim": "prolonged visual dwell produces assistance-may-be-needed events"}


@app.post("/api/v1/detections")
def ingest_detections(payload: FramePayload) -> dict:
    detections = [
        Detection(item.label, item.confidence, BoundingBox(**item.box.model_dump()))
        for item in payload.detections
    ]
    events = service.process_detections(
        detections,
        (payload.frame_width, payload.frame_height),
        payload.timestamp or datetime.now(timezone.utc),
    )
    return {"events": events}


@app.post("/api/v1/hardware-telemetry", status_code=202)
def ingest_hardware_telemetry(payload: HardwareTelemetryPayload) -> dict:
    """Persist future hardware data without treating it as present-day evidence."""
    hardware_log.parent.mkdir(parents=True, exist_ok=True)
    with hardware_log.open("a", encoding="utf-8") as stream:
        stream.write(payload.model_dump_json() + "\n")
    return {"status": "accepted", "fusion": "not enabled until calibrated hardware validation exists"}


@app.get("/api/v1/events")
def events() -> list[dict]:
    event_log = Path("rampguard/data/events.jsonl")
    if not event_log.exists():
        return []
    return [json.loads(line) for line in event_log.read_text(encoding="utf-8").splitlines() if line]

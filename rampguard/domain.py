from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class BoundingBox:
    """Pixel-coordinate detector box."""

    x_min: float
    y_min: float
    x_max: float
    y_max: float

    @property
    def width(self) -> float:
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        return self.y_max - self.y_min

    @property
    def center(self) -> tuple[float, float]:
        return ((self.x_min + self.x_max) / 2, (self.y_min + self.y_max) / 2)


@dataclass(frozen=True)
class Detection:
    label: str
    confidence: float
    box: BoundingBox


@dataclass(frozen=True)
class RampZone:
    """Normalized [0, 1] rectangle; configure it for each installed camera."""

    x_min: float
    y_min: float
    x_max: float
    y_max: float

    def pixel_box(self, width: int, height: int) -> BoundingBox:
        return BoundingBox(self.x_min * width, self.y_min * height, self.x_max * width, self.y_max * height)


class AssistanceEventType(str, Enum):
    RAMP_ASSISTANCE_MAY_BE_NEEDED = "RAMP_ASSISTANCE_MAY_BE_NEEDED"


@dataclass(frozen=True)
class AssistanceEvent:
    shelter_id: str
    camera_id: str
    track_id: int
    dwell_seconds: float
    confidence: float
    event_type: AssistanceEventType = AssistanceEventType.RAMP_ASSISTANCE_MAY_BE_NEEDED
    created_at: datetime = field(default_factory=utc_now)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    source: str = "VISION_RULE"

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["event_type"] = self.event_type.value
        result["created_at"] = self.created_at.isoformat()
        return result


@dataclass(frozen=True)
class HardwareTelemetry:
    """Optional future contract. Missing values never imply a hardware state."""

    shelter_id: str
    timestamp: datetime
    load_kg: float | None = None
    tof_distance_mm: float | None = None
    imu_vibration_rms: float | None = None
    responder_acknowledged: bool | None = None
    gsm_connected: bool | None = None


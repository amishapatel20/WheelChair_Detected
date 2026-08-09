from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.entities import AssistanceStatus, Severity, VehicleStatus


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class VehicleCreate(BaseModel):
    registration_number: str = Field(min_length=3, max_length=32)
    route_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    capacity: int = Field(default=40, ge=1)
    accessibility_enabled: bool = True
    wheelchair_capacity: int = Field(default=1, ge=0)


class VehicleUpdate(BaseModel):
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    speed: float | None = Field(default=None, ge=0)
    occupancy: int | None = Field(default=None, ge=0)
    ramp_status: str | None = None
    door_status: str | None = None
    current_status: VehicleStatus | None = None


class VehicleOut(ORMModel):
    id: str
    registration_number: str
    route_id: str
    latitude: float
    longitude: float
    speed: float
    occupancy: int
    capacity: int
    accessibility_enabled: bool
    wheelchair_capacity: int
    ramp_status: str
    door_status: str
    current_status: VehicleStatus
    last_updated: datetime


class TelemetryCreate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    speed: float = Field(ge=0)
    occupancy: int = Field(ge=0)


class TelemetryOut(ORMModel):
    id: str
    vehicle_id: str
    latitude: float
    longitude: float
    speed: float
    occupancy: int
    timestamp: datetime


class EventCreate(BaseModel):
    vehicle_id: str | None = None
    event_type: str
    severity: Severity = Severity.INFO
    source: str = "API"
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventOut(ORMModel):
    id: str
    vehicle_id: str | None
    event_type: str
    severity: Severity
    source: str
    metadata_json: dict[str, Any]
    created_at: datetime


class AlertOut(ORMModel):
    id: str
    event_id: str
    severity: Severity
    recipient: str
    message: str
    status: str
    created_at: datetime
    acknowledged_at: datetime | None


class AssistanceCreate(BaseModel):
    passenger_id: str
    vehicle_id: str
    stop_id: str
    request_type: str = Field(pattern="^(WHEELCHAIR_ASSISTANCE|RAMP_ASSISTANCE|BOARDING_ASSISTANCE|VISUAL_ASSISTANCE|OTHER)$")


class AssistanceUpdate(BaseModel):
    status: AssistanceStatus


class AssistanceOut(ORMModel):
    id: str
    passenger_id: str
    vehicle_id: str
    stop_id: str
    request_type: str
    status: AssistanceStatus
    created_at: datetime
    accepted_at: datetime | None
    completed_at: datetime | None


class RouteRequest(BaseModel):
    origin: str
    destination: str
    accessibility_requirements: list[str] = Field(default_factory=list)


class OccupancyRequest(BaseModel):
    route_id: str
    current_occupancy: int = Field(ge=0)
    capacity: int = Field(gt=0)
    hour: int = Field(ge=0, le=23)
    day_of_week: int = Field(ge=0, le=6)
    holiday: bool = False


class AnomalyRequest(BaseModel):
    speed: float = Field(ge=0)
    expected_speed: float = Field(gt=0)
    route_deviation_meters: float = Field(ge=0)
    stop_duration_seconds: float = Field(ge=0)
    telemetry_gap_seconds: float = Field(ge=0)

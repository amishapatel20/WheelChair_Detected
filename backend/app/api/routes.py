from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import AIEvent, Alert, AssistanceRequest, AssistanceStatus, Telemetry, Vehicle
from app.schemas.api import (AnomalyRequest, AssistanceCreate, AssistanceOut, AssistanceUpdate,
                             AlertOut, EventCreate, EventOut, OccupancyRequest, RouteRequest, TelemetryCreate,
                             TelemetryOut, VehicleCreate, VehicleOut, VehicleUpdate)
from app.services.analytics import detect_anomaly, predict_occupancy, rank_accessible_routes
from app.services.decision import record_event
from app.websocket.manager import manager

router = APIRouter(prefix="/api/v1")


def vehicle_or_404(db: Session, vehicle_id: str) -> Vehicle:
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.get("/vehicles", response_model=list[VehicleOut])
def list_vehicles(db: Session = Depends(get_db)) -> list[Vehicle]:
    return list(db.scalars(select(Vehicle).order_by(Vehicle.route_id)))


@router.post("/vehicles", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)) -> Vehicle:
    vehicle = Vehicle(**payload.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("/vehicles/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(vehicle_id: str, db: Session = Depends(get_db)) -> Vehicle:
    return vehicle_or_404(db, vehicle_id)


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleOut)
async def update_vehicle(vehicle_id: str, payload: VehicleUpdate, db: Session = Depends(get_db)) -> Vehicle:
    vehicle = vehicle_or_404(db, vehicle_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(vehicle, field, value)
    db.commit()
    db.refresh(vehicle)
    await manager.broadcast("vehicles", {"type": "vehicle.updated", "data": VehicleOut.model_validate(vehicle).model_dump(mode="json")})
    return vehicle


@router.post("/vehicles/{vehicle_id}/telemetry", response_model=TelemetryOut, status_code=status.HTTP_201_CREATED)
async def record_telemetry(vehicle_id: str, payload: TelemetryCreate, db: Session = Depends(get_db)) -> Telemetry:
    vehicle = vehicle_or_404(db, vehicle_id)
    for field, value in payload.model_dump().items():
        setattr(vehicle, field, value)
    telemetry = Telemetry(vehicle_id=vehicle.id, **payload.model_dump())
    db.add(telemetry)
    db.commit()
    db.refresh(telemetry)
    await manager.broadcast("vehicles", {"type": "telemetry.updated", "data": TelemetryOut.model_validate(telemetry).model_dump(mode="json")})
    return telemetry


@router.get("/vehicles/{vehicle_id}/telemetry", response_model=list[TelemetryOut])
def vehicle_telemetry(vehicle_id: str, db: Session = Depends(get_db)) -> list[Telemetry]:
    vehicle_or_404(db, vehicle_id)
    return list(db.scalars(select(Telemetry).where(Telemetry.vehicle_id == vehicle_id).order_by(Telemetry.timestamp.desc()).limit(100)))


@router.post("/events", response_model=EventOut, status_code=status.HTTP_201_CREATED)
async def create_event(payload: EventCreate, db: Session = Depends(get_db)) -> AIEvent:
    if payload.vehicle_id:
        vehicle_or_404(db, payload.vehicle_id)
    event, alerts = record_event(db, payload)
    event_data = EventOut.model_validate(event).model_dump(mode="json")
    await manager.broadcast("events", {"type": "event.created", "data": event_data})
    for alert in alerts:
        await manager.broadcast("alerts", {"type": "alert.created", "data": {"id": alert.id, "event_id": alert.event_id, "severity": alert.severity, "recipient": alert.recipient, "message": alert.message}})
    return event


@router.get("/alerts", response_model=list[AlertOut])
def list_alerts(db: Session = Depends(get_db)) -> list[Alert]:
    return list(db.scalars(select(Alert).order_by(Alert.created_at.desc()).limit(100)))


@router.post("/assistance", response_model=AssistanceOut, status_code=status.HTTP_201_CREATED)
async def create_assistance(payload: AssistanceCreate, db: Session = Depends(get_db)) -> AssistanceRequest:
    vehicle_or_404(db, payload.vehicle_id)
    request = AssistanceRequest(**payload.model_dump())
    db.add(request)
    db.flush()
    record_event(db, EventCreate(vehicle_id=request.vehicle_id, event_type="ACCESSIBILITY_ASSISTANCE_REQUESTED", severity="MEDIUM", source="ASSISTANCE", metadata={"request_id": request.id}))
    db.refresh(request)
    await manager.broadcast("assistance", {"type": "assistance.created", "data": AssistanceOut.model_validate(request).model_dump(mode="json")})
    return request


@router.get("/assistance", response_model=list[AssistanceOut])
def list_assistance(db: Session = Depends(get_db)) -> list[AssistanceRequest]:
    return list(db.scalars(select(AssistanceRequest).order_by(AssistanceRequest.created_at.desc())))


@router.patch("/assistance/{request_id}", response_model=AssistanceOut)
async def update_assistance(request_id: str, payload: AssistanceUpdate, db: Session = Depends(get_db)) -> AssistanceRequest:
    request = db.get(AssistanceRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Assistance request not found")
    request.status = payload.status
    if payload.status == AssistanceStatus.ACCEPTED:
        request.accepted_at = datetime.now(timezone.utc)
    if payload.status == AssistanceStatus.COMPLETED:
        request.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(request)
    await manager.broadcast("assistance", {"type": "assistance.updated", "data": AssistanceOut.model_validate(request).model_dump(mode="json")})
    return request


@router.post("/routes/accessible")
def accessible_route(payload: RouteRequest) -> dict:
    return rank_accessible_routes(payload)


@router.post("/predictions/occupancy")
def occupancy_prediction(payload: OccupancyRequest) -> dict:
    return predict_occupancy(payload)


@router.post("/anomalies")
def anomaly_detection(payload: AnomalyRequest) -> dict:
    return detect_anomaly(payload)

from sqlalchemy.orm import Session

from app.models.entities import AIEvent
from app.schemas.api import EventCreate
from app.services.alerting import create_alerts_for_event


def record_event(db: Session, payload: EventCreate) -> tuple[AIEvent, list]:
    """Persist normalized event metadata then route it through alert policy."""
    event = AIEvent(
        vehicle_id=payload.vehicle_id,
        event_type=payload.event_type,
        severity=payload.severity,
        source=payload.source,
        metadata_json=payload.metadata,
    )
    db.add(event)
    db.flush()
    alerts = create_alerts_for_event(db, event)
    db.commit()
    db.refresh(event)
    return event, alerts


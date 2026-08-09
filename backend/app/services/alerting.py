from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.entities import AIEvent, Alert, Severity


def create_alerts_for_event(db: Session, event: AIEvent) -> list[Alert]:
    """Create recipient-specific alerts after a cooldown de-duplication check."""
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=get_settings().alert_cooldown_seconds)
    duplicate = db.scalar(select(Alert).join(AIEvent).where(
        AIEvent.vehicle_id == event.vehicle_id,
        AIEvent.event_type == event.event_type,
        Alert.created_at >= cutoff,
    ))
    if duplicate:
        return []
    recipients = ["DRIVER"]
    if event.severity in {Severity.HIGH, Severity.CRITICAL}:
        recipients.append("CONTROL_CENTER")
    if event.event_type == "ACCESSIBILITY_ASSISTANCE_REQUESTED":
        recipients.append("PASSENGER")
    alerts = [Alert(
        event_id=event.id, severity=event.severity, recipient=recipient,
        message=f"{event.event_type.replace('_', ' ').title()} on vehicle {event.vehicle_id or 'network'}",
    ) for recipient in recipients]
    db.add_all(alerts)
    return alerts


"""initial AccessRide tables

Revision ID: 0001_initial
Revises:
Create Date: 2026-08-08
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("vehicles", sa.Column("id", sa.String(36), primary_key=True), sa.Column("registration_number", sa.String(32), nullable=False, unique=True), sa.Column("route_id", sa.String(32), nullable=False), sa.Column("latitude", sa.Float, nullable=False), sa.Column("longitude", sa.Float, nullable=False), sa.Column("speed", sa.Float, nullable=False, server_default="0"), sa.Column("occupancy", sa.Integer, nullable=False, server_default="0"), sa.Column("capacity", sa.Integer, nullable=False, server_default="40"), sa.Column("accessibility_enabled", sa.Boolean, nullable=False, server_default=sa.true()), sa.Column("wheelchair_capacity", sa.Integer, nullable=False, server_default="1"), sa.Column("ramp_status", sa.String(20), nullable=False, server_default="READY"), sa.Column("door_status", sa.String(20), nullable=False, server_default="CLOSED"), sa.Column("current_status", sa.String(16), nullable=False, server_default="ACTIVE"), sa.Column("last_updated", sa.DateTime(timezone=True), nullable=False))
    op.create_table("vehicle_telemetry", sa.Column("id", sa.String(36), primary_key=True), sa.Column("vehicle_id", sa.String(36), sa.ForeignKey("vehicles.id"), nullable=False), sa.Column("latitude", sa.Float, nullable=False), sa.Column("longitude", sa.Float, nullable=False), sa.Column("speed", sa.Float, nullable=False), sa.Column("occupancy", sa.Integer, nullable=False), sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False))
    op.create_table("ai_events", sa.Column("id", sa.String(36), primary_key=True), sa.Column("vehicle_id", sa.String(36), sa.ForeignKey("vehicles.id")), sa.Column("event_type", sa.String(64), nullable=False), sa.Column("severity", sa.String(16), nullable=False), sa.Column("source", sa.String(32), nullable=False), sa.Column("metadata_json", sa.JSON, nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_table("alerts", sa.Column("id", sa.String(36), primary_key=True), sa.Column("event_id", sa.String(36), sa.ForeignKey("ai_events.id"), nullable=False), sa.Column("severity", sa.String(16), nullable=False), sa.Column("recipient", sa.String(64), nullable=False), sa.Column("message", sa.Text, nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("acknowledged_at", sa.DateTime(timezone=True)))
    op.create_table("assistance_requests", sa.Column("id", sa.String(36), primary_key=True), sa.Column("passenger_id", sa.String(64), nullable=False), sa.Column("vehicle_id", sa.String(36), sa.ForeignKey("vehicles.id"), nullable=False), sa.Column("stop_id", sa.String(64), nullable=False), sa.Column("request_type", sa.String(64), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("accepted_at", sa.DateTime(timezone=True)), sa.Column("completed_at", sa.DateTime(timezone=True)))

def downgrade() -> None:
    op.drop_table("assistance_requests"); op.drop_table("alerts"); op.drop_table("ai_events"); op.drop_table("vehicle_telemetry"); op.drop_table("vehicles")


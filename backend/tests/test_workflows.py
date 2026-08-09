from fastapi.testclient import TestClient
from uuid import uuid4

from app.main import app


def test_vehicle_telemetry_and_assistance_workflow() -> None:
    with TestClient(app) as client:
        vehicle = client.post("/api/v1/vehicles", json={"registration_number": f"TEST-{uuid4().hex[:12]}", "route_id": "T1", "latitude": 19.0, "longitude": 72.0}).json()
        telemetry = client.post(f"/api/v1/vehicles/{vehicle['id']}/telemetry", json={"latitude": 19.01, "longitude": 72.01, "speed": 20, "occupancy": 12})
        assert telemetry.status_code == 201
        request = client.post("/api/v1/assistance", json={"passenger_id": "passenger-1", "vehicle_id": vehicle["id"], "stop_id": "stop-1", "request_type": "RAMP_ASSISTANCE"}).json()
        accepted = client.patch(f"/api/v1/assistance/{request['id']}", json={"status": "ACCEPTED"})
        assert accepted.status_code == 200
        assert accepted.json()["status"] == "ACCEPTED"


def test_accessible_routing_and_analytics() -> None:
    with TestClient(app) as client:
        routes = client.post("/api/v1/routes/accessible", json={"origin": "A", "destination": "B", "accessibility_requirements": ["wheelchair"]}).json()
        assert routes["ranked_routes"][0]["route_id"] == "204"
        prediction = client.post("/api/v1/predictions/occupancy", json={"route_id": "204", "current_occupancy": 25, "capacity": 40, "hour": 8, "day_of_week": 1}).json()
        assert len(prediction["forecasts"]) == 4

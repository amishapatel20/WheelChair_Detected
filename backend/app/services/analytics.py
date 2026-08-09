from app.schemas.api import AnomalyRequest, OccupancyRequest, RouteRequest


def predict_occupancy(request: OccupancyRequest) -> dict:
    """Explainable baseline forecast; replace with trained estimator when available."""
    peak_multiplier = 1.18 if request.hour in {7, 8, 9, 16, 17, 18} else 0.92
    weekend_multiplier = 0.78 if request.day_of_week >= 5 else 1.0
    holiday_multiplier = 0.7 if request.holiday else 1.0
    forecasts = []
    for minutes in (5, 10, 15, 30):
        trend = min(0.15, minutes / 200)
        value = min(request.capacity, round(request.current_occupancy * peak_multiplier * weekend_multiplier * holiday_multiplier * (1 + trend)))
        forecasts.append({"minutes_ahead": minutes, "predicted_occupancy": value, "occupancy_percent": round(value / request.capacity * 100, 1)})
    return {"model": "seasonal-baseline-demo", "confidence": 0.55, "forecasts": forecasts}


def detect_anomaly(request: AnomalyRequest) -> dict:
    speed_ratio = request.speed / request.expected_speed
    score = min(1.0, (request.route_deviation_meters / 500 + max(0, 0.5 - speed_ratio) + request.stop_duration_seconds / 900 + request.telemetry_gap_seconds / 300) / 2)
    reasons = []
    if request.route_deviation_meters > 150:
        reasons.append("route deviation")
    if speed_ratio < 0.35:
        reasons.append("sudden speed drop")
    if request.stop_duration_seconds > 300:
        reasons.append("unusually long stop")
    if request.telemetry_gap_seconds > 120:
        reasons.append("telemetry gap")
    return {"model": "rules-baseline-demo", "anomaly_score": round(score, 3), "is_anomaly": score >= 0.45, "reason": ", ".join(reasons) or "normal operation", "severity": "HIGH" if score >= .7 else "MEDIUM" if score >= .45 else "INFO"}


def rank_accessible_routes(request: RouteRequest) -> dict:
    wheelchair = "wheelchair" in {item.lower() for item in request.accessibility_requirements}
    options = [
        {"route_id": "204", "travel_time_minutes": 24, "distance_km": 8.4, "accessibility_score": 94, "reliability_score": 88, "crowding_score": 42, "assistance_availability": True},
        {"route_id": "411", "travel_time_minutes": 21, "distance_km": 7.9, "accessibility_score": 61, "reliability_score": 73, "crowding_score": 76, "assistance_availability": False},
    ]
    for option in options:
        accessibility_penalty = (100 - option["accessibility_score"]) * (1.8 if wheelchair else .6)
        option["cost"] = round(option["travel_time_minutes"] + option["distance_km"] * .5 + accessibility_penalty + option["crowding_score"] * .08 + (100-option["reliability_score"]) * .1, 2)
        option["accessibility_warnings"] = [] if option["accessibility_score"] >= 80 else ["Limited accessible-stop coverage"]
    return {"origin": request.origin, "destination": request.destination, "requirements": request.accessibility_requirements, "ranked_routes": sorted(options, key=lambda route: route["cost"])}


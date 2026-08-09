"""Deterministic local telemetry and event simulator for AccessRide AI."""
import argparse
import random
import time

import httpx


ROUTES = [
    (19.0760, 72.8777, "204"),
    (19.0900, 72.8900, "411"),
    (19.0650, 72.8600, "108"),
]


def seed_vehicles(client: httpx.Client, count: int) -> list[dict]:
    vehicles = client.get("/api/v1/vehicles").json()
    if vehicles:
        return vehicles
    for index in range(count):
        lat, lon, route = ROUTES[index % len(ROUTES)]
        response = client.post("/api/v1/vehicles", json={
            "registration_number": f"AR-{200 + index}",
            "route_id": route,
            "latitude": lat + index * .001,
            "longitude": lon + index * .001,
            "capacity": 40 + index % 3 * 10,
            "accessibility_enabled": True,
            "wheelchair_capacity": 2,
        })
        response.raise_for_status()
    return client.get("/api/v1/vehicles").json()


def run(base_url: str, count: int, seed: int, interval: float) -> None:
    randomizer = random.Random(seed)
    with httpx.Client(base_url=base_url, timeout=10) as client:
        vehicles = seed_vehicles(client, count)
        print(f"DEMO / SIMULATED DATA: moving {len(vehicles)} vehicles (seed={seed}). Press Ctrl+C to stop.")
        tick = 0
        while True:
            for vehicle in vehicles:
                payload = {
                    "latitude": vehicle["latitude"] + randomizer.uniform(-.0008, .0008),
                    "longitude": vehicle["longitude"] + randomizer.uniform(-.0008, .0008),
                    "speed": round(randomizer.uniform(8, 42), 1),
                    "occupancy": randomizer.randint(8, vehicle["capacity"]),
                }
                client.post(f"/api/v1/vehicles/{vehicle['id']}/telemetry", json=payload).raise_for_status()
                vehicle.update(payload)
            tick += 1
            if tick % 8 == 0:
                vehicle = vehicles[tick % len(vehicles)]
                event = randomizer.choice([
                    ("WHEELCHAIR_BOARDING", "MEDIUM"),
                    ("ACCESSIBILITY_ZONE_BLOCKED", "MEDIUM"),
                    ("POSSIBLE_FALL", "HIGH"),
                    ("CROWDING", "LOW"),
                ])
                client.post("/api/v1/events", json={"vehicle_id": vehicle["id"], "event_type": event[0], "severity": event[1], "source": "SIMULATOR", "metadata": {"demo_mode": True}}).raise_for_status()
            time.sleep(interval)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--vehicles", type=int, default=12)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--interval", type=float, default=1)
    args = parser.parse_args()
    run(args.base_url, args.vehicles, args.seed, args.interval)


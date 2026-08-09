"""Create the deterministic vehicle dataset used by the local demo."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.database import Base, SessionLocal, engine
from app.models.entities import Vehicle


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Vehicle).count():
            print("Seed skipped: vehicles already exist.")
            return
        for number, route, lat, lon in [("AR-204", "204", 19.076, 72.878), ("AR-411", "411", 19.090, 72.890), ("AR-108", "108", 19.065, 72.860)]:
            db.add(Vehicle(registration_number=number, route_id=route, latitude=lat, longitude=lon, capacity=50, wheelchair_capacity=2))
        db.commit()
        print("Seeded 3 accessible vehicles.")
    finally:
        db.close()


if __name__ == "__main__":
    main()


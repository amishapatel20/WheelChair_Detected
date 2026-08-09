from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    subprocess.run([sys.executable, str(ROOT / "scripts" / "seed_database.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "simulator" / "vehicle_simulator.py")], check=True)


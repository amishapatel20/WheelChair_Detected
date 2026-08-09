"""Train a wheelchair detector after dataset preparation and manual QA."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main(dataset: Path, model: str, epochs: int, image_size: int, batch: int, device: str) -> None:
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit("Install the optional dependency first: pip install ultralytics") from exc
    yolo = YOLO(model)
    yolo.train(
        data=str(dataset / "dataset.yaml"),
        epochs=epochs,
        imgsz=image_size,
        batch=batch,
        device=device,
        project="runs/wheelchair",
        name="baseline",
        patience=12,
        pretrained=True,
        fliplr=0.5,
        degrees=0.0,
        flipud=0.0,
        mosaic=0.5,
        close_mosaic=10,
    )
    print(json.dumps({"save_dir": str(yolo.trainer.save_dir), "dataset": str(dataset)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=Path("data/processed/wheelchair_yolo_v1"))
    parser.add_argument("--model", default="yolo11n.pt")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--image-size", type=int, default=512)
    parser.add_argument("--batch", type=int, default=8, help="Conservative default for 4 GB GPUs.")
    parser.add_argument("--device", default="0", help="Use 'cpu' only when no CUDA device is available.")
    args = parser.parse_args()
    main(args.dataset, args.model, args.epochs, args.image_size, args.batch, args.device)

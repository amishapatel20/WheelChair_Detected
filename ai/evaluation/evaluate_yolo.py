"""Evaluate an existing RampGuard wheelchair model on the held-out test split."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main(model_path: Path, dataset: Path) -> None:
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit("Install the optional dependency first: pip install ultralytics") from exc
    metrics = YOLO(str(model_path)).val(data=str(dataset / "dataset.yaml"), split="test", imgsz=512)
    output = {
        "model": str(model_path),
        "dataset": str(dataset),
        "precision": metrics.results_dict.get("metrics/precision(B)"),
        "recall": metrics.results_dict.get("metrics/recall(B)"),
        "map50": metrics.results_dict.get("metrics/mAP50(B)"),
        "map50_95": metrics.results_dict.get("metrics/mAP50-95(B)"),
    }
    report_path = model_path.parent / "test_metrics.json"
    report_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=Path("data/processed/wheelchair_yolo_v1"))
    args = parser.parse_args()
    main(args.model, args.dataset)

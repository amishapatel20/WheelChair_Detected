from pathlib import Path

from rampguard.domain import BoundingBox, Detection


class YOLOWheelchairDetector:
    """Runtime adapter for the model trained exclusively on the prepared dataset."""

    def __init__(self, model_path: Path, confidence_threshold: float = 0.45) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(f"Trained RampGuard model not found: {model_path}")
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError("Install ultralytics before loading a YOLO model.") from exc
        self._model = YOLO(str(model_path))
        self.confidence_threshold = confidence_threshold

    def detect(self, frame) -> list[Detection]:
        result = self._model(frame, conf=self.confidence_threshold, verbose=False)[0]
        detections: list[Detection] = []
        for box in result.boxes:
            class_id = int(box.cls.item())
            label = result.names[class_id]
            if label != "wheelchair":
                continue
            x_min, y_min, x_max, y_max = (float(value) for value in box.xyxy[0].tolist())
            detections.append(Detection(label, float(box.conf.item()), BoundingBox(x_min, y_min, x_max, y_max)))
        return detections


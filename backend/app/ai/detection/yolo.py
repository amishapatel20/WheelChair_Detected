from app.ai.detection.base import BaseDetector, Detection


class YOLODetector(BaseDetector):
    """Adapter for a specialized trained YOLO model, loaded only on demand."""

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError("Install ultralytics to use YOLODetector.") from exc
        self._model = YOLO(model_path)

    def detect(self, image_path: str) -> list[Detection]:
        results = self._model(image_path, verbose=False)
        detections: list[Detection] = []
        for result in results:
            for box in result.boxes:
                class_id = int(box.cls.item())
                detections.append(Detection(
                    label=result.names[class_id],
                    confidence=float(box.conf.item()),
                    bbox=tuple(float(x) for x in box.xyxy[0].tolist()),
                ))
        return detections


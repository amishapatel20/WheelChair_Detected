from app.ai.detection.base import BaseDetector, Detection


class MockDetector(BaseDetector):
    """Explicit DEMO MODE detector; it never claims image-based inference."""

    def detect(self, image_path: str) -> list[Detection]:
        return []


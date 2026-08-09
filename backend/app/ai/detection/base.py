from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    label: str
    confidence: float
    bbox: tuple[float, float, float, float]


class BaseDetector(ABC):
    @abstractmethod
    def detect(self, image_path: str) -> list[Detection]:
        """Return detections without retaining image content."""


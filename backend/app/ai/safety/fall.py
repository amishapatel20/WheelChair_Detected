from abc import ABC, abstractmethod


class FallDetector(ABC):
    @abstractmethod
    def detect(self, frame_metadata: dict) -> bool:
        """Return a result from a real pose model or declared simulation."""


class SimulatedFallDetector(FallDetector):
    """Demo-only fallback driven by explicit simulator metadata."""

    def detect(self, frame_metadata: dict) -> bool:
        return bool(frame_metadata.get("simulate_fall"))


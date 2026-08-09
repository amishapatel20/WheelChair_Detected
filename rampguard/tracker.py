from dataclasses import dataclass

from rampguard.domain import BoundingBox, Detection


def intersection_over_union(first: BoundingBox, second: BoundingBox) -> float:
    x_min = max(first.x_min, second.x_min)
    y_min = max(first.y_min, second.y_min)
    x_max = min(first.x_max, second.x_max)
    y_max = min(first.y_max, second.y_max)
    intersection = max(0.0, x_max - x_min) * max(0.0, y_max - y_min)
    union = first.width * first.height + second.width * second.height - intersection
    return intersection / union if union else 0.0


@dataclass(frozen=True)
class TrackedDetection:
    track_id: int
    detection: Detection


class IoUTracker:
    """Minimal deterministic tracker for one camera; replaceable by ByteTrack later."""

    def __init__(self, min_iou: float = 0.3, max_missing_frames: int = 15) -> None:
        self.min_iou = min_iou
        self.max_missing_frames = max_missing_frames
        self._tracks: dict[int, tuple[Detection, int]] = {}
        self._next_track_id = 1

    def update(self, detections: list[Detection]) -> list[TrackedDetection]:
        remaining = set(range(len(detections)))
        tracked: list[TrackedDetection] = []
        updated: dict[int, tuple[Detection, int]] = {}
        for track_id, (previous, missing) in self._tracks.items():
            candidates = [(intersection_over_union(previous.box, detections[index].box), index) for index in remaining]
            iou, index = max(candidates, default=(0.0, -1))
            if iou >= self.min_iou:
                detection = detections[index]
                remaining.remove(index)
                updated[track_id] = (detection, 0)
                tracked.append(TrackedDetection(track_id, detection))
            elif missing + 1 <= self.max_missing_frames:
                updated[track_id] = (previous, missing + 1)
        for index in sorted(remaining):
            track_id = self._next_track_id
            self._next_track_id += 1
            updated[track_id] = (detections[index], 0)
            tracked.append(TrackedDetection(track_id, detections[index]))
        self._tracks = updated
        return tracked


from dataclasses import dataclass
from datetime import datetime

from rampguard.domain import AssistanceEvent, Detection, RampZone
from rampguard.tracker import TrackedDetection


def overlap_fraction(box, zone) -> float:
    x_min, y_min = max(box.x_min, zone.x_min), max(box.y_min, zone.y_min)
    x_max, y_max = min(box.x_max, zone.x_max), min(box.y_max, zone.y_max)
    intersection = max(0.0, x_max - x_min) * max(0.0, y_max - y_min)
    area = box.width * box.height
    return intersection / area if area else 0.0


@dataclass
class TrackState:
    entered_zone_at: datetime
    last_center: tuple[float, float]
    alerted: bool = False


class RampZoneMonitor:
    """Explainable prolonged-dwell rule, not a claim of physical stuck detection."""

    def __init__(
        self,
        shelter_id: str,
        camera_id: str,
        zone: RampZone,
        dwell_threshold_seconds: float = 45.0,
        minimum_zone_overlap: float = 0.5,
        maximum_motion_pixels: float = 18.0,
    ) -> None:
        self.shelter_id = shelter_id
        self.camera_id = camera_id
        self.zone = zone
        self.dwell_threshold_seconds = dwell_threshold_seconds
        self.minimum_zone_overlap = minimum_zone_overlap
        self.maximum_motion_pixels = maximum_motion_pixels
        self._states: dict[int, TrackState] = {}

    def update(self, tracks: list[TrackedDetection], frame_size: tuple[int, int], timestamp: datetime) -> list[AssistanceEvent]:
        width, height = frame_size
        zone = self.zone.pixel_box(width, height)
        active_ids = {track.track_id for track in tracks}
        self._states = {track_id: state for track_id, state in self._states.items() if track_id in active_ids}
        events: list[AssistanceEvent] = []
        for track in tracks:
            detection = track.detection
            if detection.label != "wheelchair" or overlap_fraction(detection.box, zone) < self.minimum_zone_overlap:
                self._states.pop(track.track_id, None)
                continue
            state = self._states.get(track.track_id)
            center = detection.box.center
            if state is None:
                self._states[track.track_id] = TrackState(timestamp, center)
                continue
            motion = ((center[0] - state.last_center[0]) ** 2 + (center[1] - state.last_center[1]) ** 2) ** 0.5
            if motion > self.maximum_motion_pixels:
                self._states[track.track_id] = TrackState(timestamp, center)
                continue
            state.last_center = center
            dwell_seconds = (timestamp - state.entered_zone_at).total_seconds()
            if dwell_seconds >= self.dwell_threshold_seconds and not state.alerted:
                state.alerted = True
                events.append(AssistanceEvent(self.shelter_id, self.camera_id, track.track_id, dwell_seconds, detection.confidence))
        return events

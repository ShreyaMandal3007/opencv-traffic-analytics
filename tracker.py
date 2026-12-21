"""Centroid tracking for a stationary camera."""
from dataclasses import dataclass
from math import hypot


@dataclass
class Track:
    id: int
    box: tuple
    center: tuple
    missed: int = 0
    counted: bool = False


def center_of(box):
    x, y, w, h = box
    return (x + w // 2, y + h // 2)


class Tracker:
    def __init__(self, max_missed=15, max_distance=80):
        self.tracks = {}
        self.next_id = 0
        self.max_missed = max_missed
        self.max_distance = max_distance

    def update(self, boxes):
        centers = [center_of(box) for box in boxes]
        pairs = sorted((hypot(t.center[0] - c[0], t.center[1] - c[1]), tid, i)
                       for tid, t in self.tracks.items()
                       for i, c in enumerate(centers))
        used_tracks, used_boxes = set(), set()
        for distance, tid, i in pairs:
            if distance > self.max_distance or tid in used_tracks or i in used_boxes:
                continue
            t = self.tracks[tid]
            t.box, t.center, t.missed = boxes[i], centers[i], 0
            used_tracks.add(tid)
            used_boxes.add(i)
        for tid in list(self.tracks):
            if tid not in used_tracks:
                self.tracks[tid].missed += 1
                if self.tracks[tid].missed > self.max_missed:
                    del self.tracks[tid]
        for i, box in enumerate(boxes):
            if i not in used_boxes:
                tid = self.next_id
                self.next_id += 1
                self.tracks[tid] = Track(tid, box, centers[i])
        return [t for t in self.tracks.values() if t.missed == 0]

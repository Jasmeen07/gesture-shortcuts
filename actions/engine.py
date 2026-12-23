import json
import math
from collections import deque
from pathlib import Path

from actions.decision import DecisionFilter
from features.motion import hand_info, to_path
from features.normalise import normalise
from models.dtw import dtw, trim
from models.knn import predict
from storage.store import load

FILE = Path(__file__).resolve().parents[1] / "data" / "swipes.json"


def is_open(p):
    return all(math.dist(p[0], p[tip]) > 1.1 * math.dist(p[0], p[tip - 2])
               for tip in (8, 12, 16, 20))


class Engine:
    def __init__(self):
        self.samples = [(s["label"], s["vector"]) for s in load()]
        self.swipes = [(s["label"], trim(s["path"]))
                       for s in json.loads(FILE.read_text())]
        self.gate = DecisionFilter(hold=0.8, cooldown=1.0)
        self.track, self.recent = deque(), deque()
        self.locked, self.pose = False, "none"
        self.last_open, self.last_fire, self.last_label = 0.0, 0.0, ""

    def update(self, points, now):
        """Return the gesture that just fired, or None."""
        opened = bool(points) and is_open(points)
        if opened:
            self.last_open = now
        else:
            self.locked = False

        if points:
            self.recent.append((now, hand_info(points)))
        else:
            self.recent.clear()
        while self.recent and now - self.recent[0][0] > 0.3:
            self.recent.popleft()
        still = len(self.recent) > 2 and math.dist(
            self.recent[0][1][0],
            self.recent[-1][1][0]) < 0.3 * self.recent[-1][1][1]

        swipe = self._swipe(points, now)

        self.pose = "none"
        if points and still and not self.locked:
            self.pose = predict(self.samples, normalise(points))[0]
        return swipe or self.gate.update(self.pose, now)

    def _swipe(self, points, now):
        is_palm = now - self.last_open < 0.6
        if points and is_palm and now - self.last_fire >= 0.8:
            self.track.append((now, hand_info(points)))
        elif not is_palm:
            self.track.clear()
        while self.track and now - self.track[0][0] > 0.8:
            self.track.popleft()
        if len(self.track) < 6:
            return None

        path = trim(to_path([info for _, info in self.track]))
        moved, drift = path[-1]
        if abs(moved) <= 1.0 or abs(moved) <= 1.2 * abs(drift):
            return None
        distance, label = min((dtw(path, s), name) for name, s in self.swipes)
        if label == "none" or distance >= 0.6:
            return None

        swipe_back = label != self.last_label and now - self.last_fire < 1.2
        self.track.clear()
        self.locked = True
        if swipe_back:
            return None
        self.last_fire, self.last_label = now, label
        return label
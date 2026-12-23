import json
import math
import time
from collections import deque
from pathlib import Path

import pyautogui

from capture.camera import frames, show
from features.motion import hand_info, to_path

FILE = Path(__file__).resolve().parents[1] / "data" / "swipes.json"
THRESHOLD = 0.8   # lower = stricter
MIN_MOVE = 1.0    # sideways movement, in hand sizes
OPEN_RATIO = 1.1  # lower = easier to count as an open palm
OPEN_GRACE = 0.6  # seconds the palm may be lost while moving
KEYS = {"swipe_right": "right", "swipe_left": "left"}


def is_open(p):
    """True if all four fingers are stretched out."""
    return all(math.dist(p[0], p[tip]) > OPEN_RATIO * math.dist(p[0], p[tip - 2])
               for tip in (8, 12, 16, 20))


def trim(path, n=20):
    """Keep only the moving part of a path and resample it to n points."""
    xs = [x for x, _ in path]
    peak = max(xs, key=lambda x: abs(x - xs[0])) - xs[0]
    if not peak:
        return path
    progress = [(x - xs[0]) / peak for x in xs]
    end = next(i for i, p in enumerate(progress) if p >= 0.9)
    start = max(i for i in range(end) if progress[i] <= 0.1)
    part = path[start:end + 1]
    x0, y0 = part[0]
    result = []
    for k in range(n):
        pos = k * (len(part) - 1) / (n - 1)
        i = min(int(pos), len(part) - 2)
        t = pos - i
        (ax, ay), (bx, by) = part[i], part[i + 1]
        result.append((ax + (bx - ax) * t - x0, ay + (by - ay) * t - y0))
    return result


def dtw(a, b):
    """Distance between two paths, allowing for different speeds."""
    row = [0.0] + [math.inf] * len(b)
    for p in a:
        new = [math.inf]
        for j, q in enumerate(b, 1):
            new.append(math.dist(p, q) + min(row[j], row[j - 1], new[j - 1]))
        row = new
    return row[-1] / len(a)


if not FILE.exists():
    raise SystemExit("No swipes yet. Run: python -m capture.swipe_recorder")
swipes = [(s["label"], trim(s["path"]))
          for s in json.loads(FILE.read_text())]

track, enabled, message = deque(), False, ""
last_open, last_fire, last_label = 0.0, 0.0, ""

for frame, points in frames():
    now = time.monotonic()
    if points and is_open(points):
        last_open = now
    is_palm = now - last_open < OPEN_GRACE
    if points and is_palm and now - last_fire >= 0.8:
        track.append((now, hand_info(points)))
    elif not is_palm:
        track.clear()
    while track and now - track[0][0] > 0.8:
        track.popleft()

    moved = 0.0
    if len(track) >= 6:
        path = trim(to_path([info for _, info in track]))
        moved, drift = path[-1]
        if abs(moved) > MIN_MOVE and abs(moved) > 1.2 * abs(drift):
            distance, label = min((dtw(path, s), name) for name, s in swipes)
            message = f"{label} {distance:.2f}"
            swipe_back = label != last_label and now - last_fire < 1.2
            if label in KEYS and distance < THRESHOLD:
                if swipe_back:
                    print("Ignored swipe back:", message)
                    track.clear()
                else:
                    print("Detected:", message)
                    if enabled:
                        pyautogui.press(KEYS[label])
                    track.clear()
                    last_fire, last_label = now, label
            else:
                print("Rejected:", message)

    status = "ON" if enabled else "OFF"
    palm = "open" if is_palm else "closed"
    key = show(frame, f"{status} {palm} move {moved:.1f} {message}")
    if key == ord("q"):
        break
    if key == ord("e"):
        enabled = not enabled
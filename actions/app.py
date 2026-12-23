#live.py and swipe_live.py are not needed anymore because their functionality has been merged into app.py. We can delete them to simplify the codebase and avoid redundancy.
import json
import math
import time
from collections import deque
from pathlib import Path

import pyautogui

from actions.decision import DecisionFilter
from actions.runner import run
from capture.camera import frames, show
from features.motion import hand_info, to_path
from features.normalise import normalise
from models.dtw import dtw, trim
from models.knn import predict
from storage.store import load

FILE = Path(__file__).resolve().parents[1] / "data" / "swipes.json"
SWIPE_THRESHOLD = 0.6
MIN_MOVE = 1.0
STILL_LIMIT = 0.3  # hand sizes moved in 0.3 s and still counted as "still"
KEYS = {"swipe_right": "right", "swipe_left": "left"}


def is_open(p):
    return all(math.dist(p[0], p[tip]) > 1.1 * math.dist(p[0], p[tip - 2])
               for tip in (8, 12, 16, 20))


samples = [(s["label"], s["vector"]) for s in load()]
swipes = [(s["label"], trim(s["path"]))
          for s in json.loads(FILE.read_text())]
gate = DecisionFilter(hold=0.8, cooldown=1.0)

track, recent = deque(), deque()
enabled, locked, message = False, False, ""
last_open, last_fire, last_label = 0.0, 0.0, ""

for frame, points in frames():
    now = time.monotonic()
    opened = bool(points) and is_open(points)
    if opened:
        last_open = now
    else:
        locked = False  # closing or lowering the hand unlocks poses

    # Is the hand still?
    if points:
        recent.append((now, hand_info(points)))
    else:
        recent.clear()
    while recent and now - recent[0][0] > 0.3:
        recent.popleft()
    still = len(recent) > 2 and math.dist(
        recent[0][1][0], recent[-1][1][0]) < STILL_LIMIT * recent[-1][1][1]

    # Swipes
    is_palm = now - last_open < 0.6
    if points and is_palm and now - last_fire >= 0.8:
        track.append((now, hand_info(points)))
    elif not is_palm:
        track.clear()
    while track and now - track[0][0] > 0.8:
        track.popleft()

    if len(track) >= 6:
        path = trim(to_path([info for _, info in track]))
        moved, drift = path[-1]
        if abs(moved) > MIN_MOVE and abs(moved) > 1.2 * abs(drift):
            distance, label = min((dtw(path, s), name) for name, s in swipes)
            if label in KEYS and distance < SWIPE_THRESHOLD:
                swipe_back = label != last_label and now - last_fire < 1.2
                track.clear()
                locked = True
                if not swipe_back:
                    last_fire, last_label = now, label
                    message = label
                    print("Swipe:", label)
                    if enabled:
                        pyautogui.press(KEYS[label])

    # Poses: only when still and not just after a swipe
    pose = "none"
    if points and still and not locked:
        pose = predict(samples, normalise(points))[0]
    fired = gate.update(pose, now)
    if fired:
        message = fired
        print("Pose:", fired)
        if enabled:
            run(fired)

    status = "ON" if enabled else "OFF"
    key = show(frame, f"{status} {pose} last: {message} (e, q)")
    if key == ord("q"):
        break
    if key == ord("e"):
        enabled = not enabled
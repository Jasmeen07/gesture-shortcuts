import json
import time
from pathlib import Path

from capture.camera import frames, show
from features.motion import hand_info, to_path

FILE = Path(__file__).resolve().parents[1] / "data" / "swipes.json"
LABELS = {"r": "swipe_right", "l": "swipe_left", "n": "none"}
SESSION = time.strftime("%Y%m%d-%H%M%S")

swipes = json.loads(FILE.read_text()) if FILE.exists() else []
label, start_at, track, message = None, 0.0, [], ""

for frame, points in frames():
    now = time.monotonic()
    if label and now >= start_at:
        if points:
            track.append(hand_info(points))
        if now - start_at >= 1.0:
            if len(track) >= 10:
                swipes.append({"label": label, "session": SESSION,
                               "path": to_path(track)})
                FILE.write_text(json.dumps(swipes))
                count = sum(s["label"] == label and s["session"] == SESSION
                            for s in swipes)
                message = f"saved {label} ({count})"
            else:
                message = "hand lost, try again"
            label = None

    if label:
        text = f"{label}: {'get ready' if now < start_at else 'MOVE'}"
    else:
        text = f"r right  l left  n none  q quit  {message}"
    key = chr(show(frame, text))
    if key == "q":
        break
    if key in LABELS and not label:
        label, start_at, track = LABELS[key], now + 1.0, []
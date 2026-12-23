import time

from capture.camera import frames, show
from features.normalise import normalise
from storage.store import add

LABELS = {"1": "open_palm", "2": "thumb_up", "3": "fist", "0": "none"}
SESSION = time.strftime("%Y%m%d-%H%M%S")
BURST = 30

label, start_at, last, batch = None, 0.0, 0.0, []
counts = {name: 0 for name in LABELS.values()}

for frame, points in frames():
    now = time.monotonic()
    if label and now >= start_at and points and now - last >= 0.1:
        batch.append(normalise(points))
        last = now
    if label and len(batch) == BURST:
        for vector in batch:
            add(label, SESSION, vector)
        counts[label] += BURST
        label, batch = None, []

    if label:
        text = f"{label}: {'get ready' if now < start_at else len(batch)}"
    else:
        text = "1 palm  2 thumb  3 fist  0 none  q quit"
    key = chr(show(frame, text))
    if key == "q":
        break
    if key in LABELS and not label:
        label, start_at, batch = LABELS[key], now + 2, []

print("Saved this session:", counts)
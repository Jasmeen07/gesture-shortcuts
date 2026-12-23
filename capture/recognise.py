from capture.camera import frames, show
from features.normalise import normalise
from models.knn import predict
from storage.store import load

samples = [(s["label"], s["vector"]) for s in load()]
if not samples:
    raise SystemExit("No samples yet. Run: python -m capture.recorder")

for frame, points in frames():
    label, distance = "none", 0.0
    if points:
        label, distance = predict(samples, normalise(points))
    if show(frame, f"{label}  distance {distance:.2f}  (q quit)") == ord("q"):
        break
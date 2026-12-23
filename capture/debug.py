import math

from capture.camera import frames, show
from features.normalise import normalise
from models.knn import extend
from storage.store import load

samples = [(s["label"], extend(s["vector"])) for s in load()]

for frame, points in frames():
    text = "no hand"
    if points:
        v = extend(normalise(points))
        nearest = sorted((math.dist(s, v), label) for label, s in samples)[:5]
        text = " ".join(f"{label[:4]}:{d:.1f}" for d, label in nearest)
    if show(frame, text) == ord("q"):
        break
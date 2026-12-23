import time

from actions.decision import DecisionFilter
from actions.runner import run
from capture.camera import frames, show
from features.normalise import normalise
from models.knn import predict
from storage.store import load

samples = [(s["label"], s["vector"]) for s in load()]
gate = DecisionFilter(hold=0.5, cooldown=1.0)
enabled = False

for frame, points in frames():
    label = predict(samples, normalise(points))[0] if points else "none"
    fired = gate.update(label, time.monotonic())
    if fired and enabled:
        run(fired)
        print("Fired:", fired)

    status = "ON" if enabled else "OFF"
    key = show(frame, f"{status}  {label}  (e on/off, q quit)")
    if key == ord("q"):
        break
    if key == ord("e"):
        enabled = not enabled
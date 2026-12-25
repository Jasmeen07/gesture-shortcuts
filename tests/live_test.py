import time
from collections import Counter
import random

from actions.engine import Engine
from capture.camera import frames, show

GESTURES = ["open_palm", "thumb_up", "fist", "swipe_right", "swipe_left"]
TRIALS = 5           # per gesture; use 10 or 20 for a fuller test
IDLE_SECONDS = 120   # false-trigger test
TRIAL_SECONDS = 6

engine = Engine()
todo = GESTURES * TRIALS
random.shuffle(todo)
results, false_hits = Counter(), Counter()

index, phase, key = 0, "rest", 0
since = time.monotonic()

for frame, points in frames():
    now = time.monotonic()
    passed = now - since

    if phase == "rest":
        engine.update(None, now)  # ignore the hand between trials
        text = f"{index + 1}/{len(todo)} next: {todo[index]} (SPACE)"
        if key == ord(" "):
            phase, since = "go", now
    elif phase == "go":
        fired = engine.update(points, now)
        text = f"DO: {todo[index]}"
        if fired or passed > TRIAL_SECONDS:
            result = fired or "missed"
            results[(todo[index], result)] += 1
            print(f"asked {todo[index]}, got {result}")
            index, since = index + 1, now
            phase = "rest" if index < len(todo) else "ready"
    elif phase == "ready":
        engine.update(None, now)
        text = "No gestures now. SPACE to start idle test"
        if key == ord(" "):
            phase, since = "idle", now
    else:
        fired = engine.update(points, now)
        if fired:
            false_hits[fired] += 1
            print("false trigger:", fired)
        text = f"Use laptop normally: {int(IDLE_SECONDS - passed)}s"
        if passed > IDLE_SECONDS:
            break

    key = show(frame, text)
    if key == ord("q"):
        break

print("\nCorrect:")
for name in GESTURES:
    total = sum(n for (asked, _), n in results.items() if asked == name)
    print(f"  {name}: {results[(name, name)]}/{total}")
print("Mistakes:")
for (asked, got), n in results.items():
    if asked != got:
        print(f"  {asked} -> {got}: {n}")
if phase == "idle":
    seconds = min(int(time.monotonic() - since), IDLE_SECONDS)
    print(f"False triggers: {sum(false_hits.values())} in {seconds}s",
          dict(false_hits))
else:
    print("Idle test not run.")
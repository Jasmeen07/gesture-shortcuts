# Gesture Shortcuts: Documentation

## 1. What the project does

The app watches your hand through a webcam and presses a keyboard key when it sees a gesture. There are two kinds of gesture:

- **Pose:** a hand shape held still (open palm, thumbs up, fist, or your own).
- **Swipe:** an open palm moving left or right.

You teach it by recording examples. No GPU is needed.

## 2. The flow

```
webcam frame                      capture/camera.py
  -> 21 hand points               MediaPipe
  -> decide what is happening     actions/engine.py
       still hand  -> pose        models/knn.py
       moving palm -> swipe       models/dtw.py
  -> press the mapped key         actions/runner.py or ui/app.py
```

## 3. Project files

| File | Job |
|---|---|
| `main.py` | Opens the app |
| `ui/app.py` | Window: camera view, pose recording, key mapping, on/off |
| `capture/camera.py` | Reads the webcam and finds hand points |
| `capture/recorder.py` | Records poses from the terminal |
| `capture/swipe_recorder.py` | Records swipes |
| `capture/recognise.py` | Shows the recognised pose live |
| `capture/debug.py` | Shows the 5 closest saved poses |
| `features/normalise.py` | Makes a pose independent of position and size |
| `features/motion.py` | Turns wrist movement into a path |
| `models/knn.py` | Recognises poses |
| `models/dtw.py` | Compares swipe paths |
| `models/evaluate.py` | Measures pose accuracy across sessions |
| `actions/engine.py` | Combines poses and swipes |
| `actions/decision.py` | Requires a hold and prevents repeats |
| `actions/runner.py` | Presses the key for a gesture |
| `storage/store.py` | Saves and loads pose samples |
| `storage/mapping.py` | Saves which key each gesture presses |
| `storage/delete.py`, `delete_swipes.py` | Remove bad recordings |
| `tests/test_core.py` | Small automatic tests |
| `tests/live_test.py` | Guided test with the camera |

Data is kept in `data/`: `samples.json` (poses), `swipes.json` (swipes) and `mapping.json` (keys). Git ignores this folder, so back it up yourself.

## 4. Ideas you need first

**Landmarks.** MediaPipe gives 21 points per hand. Point 0 is the wrist, 1-4 the thumb, 5-8 the index finger, 9-12 the middle, 13-16 the ring and 17-20 the little finger. The last number in each group is the fingertip.

**Normalising.** `normalise.py` subtracts the wrist position from every point, then divides by the farthest point's distance. A hand in a corner or far from the camera then looks much like one in the centre. It does not remove rotation or tilt.

**Session.** One run of a recorder. Testing on a session the model has not seen is fairer than testing on frames next to the training ones.

## 5. `models/knn.py`: which pose is this?

KNN means k-nearest neighbours. It finds the saved examples most similar to the current hand and lets them vote.

```python
import math
from collections import Counter
from functools import lru_cache


def extend(v):
    """Points, plus thumb distances, plus how bent each finger joint is."""
    points = list(zip(v[::2], v[1::2]))
    features = list(v) + [2 * math.dist(points[4], points[i])
                          for i in (5, 6, 10, 14)]
    for base in (1, 5, 9, 13, 17):
        chain = [0, base, base + 1, base + 2, base + 3]
        for a, b, c in zip(chain, chain[1:], chain[2:]):
            first = math.atan2(points[b][1] - points[a][1],
                               points[b][0] - points[a][0])
            second = math.atan2(points[c][1] - points[b][1],
                                points[c][0] - points[b][0])
            turn = (second - first + math.pi) % (2 * math.pi) - math.pi
            features.append(abs(turn) / math.pi)
    return features


@lru_cache(maxsize=None)
def cached(v):
    return extend(v)


def predict(samples, vector, k=5, threshold=2.5):
    """samples: list of (label, vector). Returns (label, nearest distance)."""
    if not samples:
        return "none", math.inf
    vector = extend(vector)
    nearest = sorted((math.dist(cached(tuple(v)), vector), label)
                     for label, v in samples)[:k]
    if nearest[0][0] > threshold:
        return "none", nearest[0][0]
    label = Counter(label for _, label in nearest).most_common(1)[0][0]
    return label, nearest[0][0]
```

### `extend`
- `zip(v[::2], v[1::2])` turns the 42 numbers back into 21 (x, y) pairs.
- Four distances from the thumb tip are added, doubled so they count for more. They help separate fist from thumbs up.
- For each finger, it looks at three joints and measures how much the direction turns. `0` is straight and `1` is folded fully back.
- The result has 61 numbers: 42 positions, 4 distances and 15 angles.

### `cached`
`lru_cache` remembers results, so each saved sample is processed only once. It needs a tuple because lists cannot be cache keys.

### `predict`
1. Returns `none` if nothing has been recorded.
2. Measures the distance to every sample and keeps the 5 closest.
3. If even the closest is farther than 2.5, returns `none`.
4. Otherwise the most common label among the 5 wins.

A lower threshold is stricter: fewer false gestures, but more missed ones.

## 6. `models/dtw.py`: which swipe is this?

DTW means Dynamic Time Warping. It compares two movements even if one is faster in places.

```python
import math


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
```

### `trim`
1. Finds the farthest sideways movement from the start (`peak`).
2. Expresses each point as progress toward that peak, from 0 to 1.
3. Cuts the path from about 10% to 90% of the movement, removing still parts.
4. Rebuilds it as 20 evenly spaced points that start at (0, 0).

### `dtw`
It fills a table one row at a time. Each cell is the distance between two points plus the cheapest way of reaching that cell: from above, diagonally or from the left. The final cell, divided by the path length, is the score. **Smaller means more alike.**

## 7. `actions/engine.py`: what should happen now?

`knn.py` and `dtw.py` only compare. The engine decides when to trust them.

```python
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
```

### `update`, once per frame
1. **Open palm?** `is_open` checks that all four fingertips are farther from the wrist than their middle joints.
2. **Still?** The wrist must have moved less than 0.3 hand sizes in the last 0.3 seconds.
3. **Swipe?** It calls `_swipe`.
4. **Pose?** KNN runs only for a still, unlocked hand.
5. **Fire?** `DecisionFilter` requires the pose for 0.8 seconds and fires once per hold.

### `_swipe`
It keeps 0.8 seconds of wrist positions while the palm is open. A swipe must move more than one hand size, be mostly sideways and match a recording with a score under 0.6.

### Protections
| Rule | Problem it prevents |
|---|---|
| Hold for 0.8 s | A passing pose firing |
| Once per hold, 1 s cooldown | One pose firing many times |
| Lock after a swipe | A swipe also triggering play/pause |
| Ignore opposite swipe for 1.2 s | The returning hand counting as a swipe |

## 8. Running it

Run from the project folder with `.venv` active.

```
python main.py                    # app
python -m capture.swipe_recorder  # record swipes (needed before first run)
python -m models.evaluate         # pose accuracy
python -m capture.debug           # inspect matches
python -m tests.live_test         # guided test
python -m unittest discover -s tests -t .
```

## 9. Changing behaviour

| To change | Edit |
|---|---|
| Pose strictness | `threshold` in `knn.py` |
| Hold time | `hold` in `engine.py` |
| Swipe strictness | `distance >= 0.6` in `engine.py` |
| Swipe width | `abs(moved) <= 1.0` in `engine.py` |
| Keys | The app's Action row |

Change one value at a time, then rerun the live test.

## 10. Results and limits

- Guided test: 25/25 correct (5 trials per gesture, one user).
- False triggers: 7 in 2 minutes (5 fist, 2 swipe left).
- Pose accuracy across sessions: 91.0%, a bit optimistic because the threshold was chosen on the same data.
- Fist is the weakest gesture. Tilt, lighting and other people's hands are not well tested.


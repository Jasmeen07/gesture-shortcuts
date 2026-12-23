import math
from collections import Counter

def extend(v):
    """Add thumb-tip distances so fist and thumbs up differ more."""
    points = list(zip(v[::2], v[1::2]))
    return list(v) + [2 * math.dist(points[4], points[i]) for i in (5, 6, 10, 14)]

def predict(samples, vector, k=5, threshold=1.5):
    """samples: list of (label, vector). Returns (label, nearest distance).

    The threshold is a starting guess: tune it on your own recordings.
    """
    if not samples:
        return "none", math.inf
    vector = extend(vector)
    nearest = sorted((math.dist(extend(v), vector), label)
                    for label, v in samples)[:k]
    if nearest[0][0] > threshold:
        return "none", nearest[0][0]
    label = Counter(label for _, label in nearest).most_common(1)[0][0]
    return label, nearest[0][0]

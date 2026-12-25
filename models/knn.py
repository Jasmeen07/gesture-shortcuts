import math
from collections import Counter
from functools import lru_cache

# def extend(v):
#     """Add thumb-tip distances so fist and thumbs up differ more."""
#     points = list(zip(v[::2], v[1::2]))
#     return list(v) + [2 * math.dist(points[4], points[i]) for i in (5, 6, 10, 14)]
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
    """samples: list of (label, vector). Returns (label, nearest distance).

    The threshold is a starting guess: tune it on your own recordings.
    """
    if not samples:
        return "none", math.inf
    vector = extend(vector)
    nearest = sorted((math.dist(cached(tuple(v)), vector), label)
              for label, v in samples)[:k]
    if nearest[0][0] > threshold:
        return "none", nearest[0][0]
    label = Counter(label for _, label in nearest).most_common(1)[0][0]
    return label, nearest[0][0]

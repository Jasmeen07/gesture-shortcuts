import math
import statistics


def hand_info(points):
    """Return (wrist position, hand size) for one frame."""
    return points[0], math.dist(points[0], points[9])


def to_path(track, n=20):
    """track: list of hand_info results, in time order."""
    scale = statistics.median(size for _, size in track) or 1.0
    x0, y0 = track[0][0]
    path = []
    for i in range(n):
        (x, y), _ = track[round(i * (len(track) - 1) / (n - 1))]
        path.append([(x - x0) / scale, (y - y0) / scale])
    return path
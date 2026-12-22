import math


def normalise(points):
    """21 (x, y) points -> 42 numbers, independent of hand position and size.

    Pass pixel coordinates, so the aspect ratio does not distort the shape.
    """
    wx, wy = points[0]
    shifted = [(x - wx, y - wy) for x, y in points]
    scale = max(math.hypot(x, y) for x, y in shifted) or 1.0
    return [v / scale for point in shifted for v in point]

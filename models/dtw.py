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
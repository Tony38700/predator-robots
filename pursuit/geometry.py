import math

DIRS = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
_DIR_NORMS = tuple(math.hypot(dx, dy) for dx, dy in DIRS)
DIAGONALS = frozenset(d for d in DIRS if d[0] != 0 and d[1] != 0)


def nearest_direction(vx, vy):
    if vx == 0 and vy == 0:
        return (0, 0)
    norm = math.hypot(vx, vy)
    best, best_cos = None, -2.0
    for d, dn in zip(DIRS, _DIR_NORMS):
        c = (vx * d[0] + vy * d[1]) / (norm * dn)
        if c > best_cos + 1e-9:
            best, best_cos = d, c
    return best


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def inconv(point, hull, degenerate_edge=True):
    n = len(hull)
    if n == 0 or (n < 3 and not degenerate_edge):
        return 1.0
    if n == 1:
        return 0.5 if point == hull[0] else 1.0
    if n == 2:
        a, b = hull
        on_segment = (_cross(a, b, point) == 0
                      and min(a[0], b[0]) <= point[0] <= max(a[0], b[0])
                      and min(a[1], b[1]) <= point[1] <= max(a[1], b[1]))
        return 0.5 if on_segment else 1.0
    on_edge = False
    for k in range(n):
        c = _cross(hull[k], hull[(k + 1) % n], point)
        if c < 0:
            return 1.0
        if c == 0:
            on_edge = True
    return 0.5 if on_edge else 0.0

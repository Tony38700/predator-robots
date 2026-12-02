import math

from .geometry import convex_hull, inconv


def f_repel(nnd, d_min):
    if nnd < d_min:
        return math.exp(-2.0 * (nnd - d_min))
    return 1.0


def f_closure(prey, team):
    return inconv(prey, convex_hull(team))


def f_expanse(prey, team):
    px, py = prey
    return sum(math.hypot(x - px, y - py) for x, y in team) / len(team)


def _std(values, ddof=0):
    n = len(values)
    m = sum(values) / n
    return math.sqrt(sum((v - m) ** 2 for v in values) / (n - ddof))


def _distance(dx, dy, norm):
    if norm == "l1":
        return abs(dx) + abs(dy)
    return math.hypot(dx, dy)


def bins_2x2(prey, team):
    n = [0.0, 0.0, 0.0, 0.0]
    for x, y in team:
        dx, dy = x - prey[0], y - prey[1]
        left = 1.0 if dx < 0 else (0.5 if dx == 0 else 0.0)
        right = 1.0 - left
        top = 1.0 if dy < 0 else (0.5 if dy == 0 else 0.0)
        bottom = 1.0 - top
        n[0] += left * top
        n[1] += right * top
        n[2] += left * bottom
        n[3] += right * bottom
    return n


def bins_3x3(prey, team):
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    for x, y in team:
        dx, dy = x - prey[0], y - prey[1]
        col = 0 if dx < 0 else (1 if dx == 0 else 2)
        row = 0 if dy < 0 else (1 if dy == 0 else 2)
        grid[row][col] += 1
    axial = [grid[0][1], grid[1][0], grid[1][2], grid[2][1]]
    diagonal = [grid[0][0], grid[0][2], grid[2][0], grid[2][2]]
    return axial, diagonal


def f_uniformity_eq6(prey, team, ddof=0):
    return _std(bins_2x2(prey, team), ddof)


def f_uniformity_eq7(prey, team, ddof=0):
    axial, diagonal = bins_3x3(prey, team)
    return _std(axial, ddof) + _std(diagonal, ddof)


def f_uniformity(prey, team, mode="switch", ddof=0):
    if mode == "eq7":
        return f_uniformity_eq7(prey, team, ddof)
    u6 = f_uniformity_eq6(prey, team, ddof)
    if mode == "eq6":
        return u6
    if u6 < 1e-12:
        return f_uniformity_eq7(prey, team, ddof)
    return u6


def team_fitness(prey, others, candidate, d_min=1.0, mode="switch"):
    team = list(others) + [candidate]
    if candidate == prey:
        return math.inf
    if others:
        nnd = min(math.hypot(candidate[0] - x, candidate[1] - y) for x, y in others)
    else:
        nnd = math.inf
    return f_repel(nnd, d_min) * (
        f_closure(prey, team) + f_expanse(prey, team) + f_uniformity(prey, team, mode)
    )


class FitnessEvaluator:

    def __init__(self, prey, others, d_min=1.0, mode="switch", norm="l2", ddof=0, degenerate_edge=True):
        self.prey = prey
        self.others = list(others)
        self.d_min = d_min
        self.mode = mode
        self.norm = norm
        self.ddof = ddof
        self.degenerate_edge = degenerate_edge
        self.n_team = len(self.others) + 1
        px, py = prey
        self._dist_sum = sum(_distance(x - px, y - py, norm) for x, y in self.others)
        self._cache = {}
        self.evals = 0
        self.evals_eq7 = 0

    def __call__(self, pos):
        v = self._cache.get(pos)
        if v is None:
            v = self._evaluate(pos)
            self._cache[pos] = v
        return v

    def _uniformity(self, prey, team):
        mode, ddof = self.mode, self.ddof
        if mode == "eq7":
            self.evals_eq7 += 1
            return f_uniformity_eq7(prey, team, ddof)
        u6 = f_uniformity_eq6(prey, team, ddof)
        if mode == "eq6":
            return u6
        if u6 < 1e-12:
            self.evals_eq7 += 1
            return f_uniformity_eq7(prey, team, ddof)
        return u6

    def _evaluate(self, pos):
        prey = self.prey
        self.evals += 1
        if pos == prey:
            return math.inf
        px, py = prey
        nnd2 = None
        for x, y in self.others:
            d2 = (x - pos[0]) ** 2 + (y - pos[1]) ** 2
            if nnd2 is None or d2 < nnd2:
                nnd2 = d2
        repel = 1.0 if nnd2 is None else f_repel(math.sqrt(nnd2), self.d_min)
        team = self.others + [pos]
        closure = inconv(prey, convex_hull(team), self.degenerate_edge)
        expanse = (self._dist_sum + _distance(pos[0] - px, pos[1] - py, self.norm)) / self.n_team
        uniformity = self._uniformity(prey, team)
        return repel * (closure + expanse + uniformity)

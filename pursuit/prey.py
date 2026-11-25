from .config import Config
from .geometry import DIRS, nearest_direction


def _cos(a, b):
    na = (a[0] ** 2 + a[1] ** 2) ** 0.5
    nb = (b[0] ** 2 + b[1] ** 2) ** 0.5
    return (a[0] * b[0] + a[1] * b[1]) / (na * nb)


class StillPrey:
    kind = "still"

    def __init__(self, cfg=None):
        self.cfg = cfg or Config()

    def next_position(self, world, rng):
        return world.prey


class RandomPrey(StillPrey):
    kind = "random"

    def next_position(self, world, rng):
        moves = world.legal_moves(world.prey)
        if not moves:
            return world.prey
        d = rng.choice(moves)
        return (world.prey[0] + d[0], world.prey[1] + d[1])


class LinearPrey(StillPrey):
    kind = "linear"

    def __init__(self, cfg=None):
        super().__init__(cfg)
        self.heading = None
        self._rng = None

    def _predator_counts(self, world):
        px, py = world.prey
        counts = {d: 0 for d in DIRS}
        for ox, oy in world.preds:
            vx, vy = ox - px, oy - py
            if self.cfg.heading_count == "halfplane":
                for d in DIRS:
                    if vx * d[0] + vy * d[1] > 0:
                        counts[d] += 1
            else:
                counts[nearest_direction(vx, vy)] += 1
        return counts

    def _choose_heading(self, world):
        px, py = world.prey
        counts = self._predator_counts(world)
        best, best_count = [], None
        for d in DIRS:
            if self.cfg.heading_in_bounds and not world.in_bounds((px + d[0], py + d[1])):
                continue
            if best_count is None or counts[d] < best_count:
                best, best_count = [d], counts[d]
            elif counts[d] == best_count:
                best.append(d)
        if not best:
            return None
        if self.cfg.heading_tie == "random" and self._rng is not None:
            return self._rng.choice(best)
        return best[0]

    def _needs_new_heading(self, world):
        if self.heading is None:
            return True
        if self.cfg.edge_rule == "on_wall":
            ahead = (world.prey[0] + self.heading[0], world.prey[1] + self.heading[1])
            return not world.in_bounds(ahead)
        return world.on_edge(world.prey)

    def _update_heading(self, world):
        if self._needs_new_heading(world):
            self.heading = self._choose_heading(world)

    def _blocked_move(self, world, rng):
        return world.prey

    def next_position(self, world, rng):
        self._rng = rng
        self._update_heading(world)
        d = self.heading
        if d is not None and world.legal(world.prey, d):
            return (world.prey[0] + d[0], world.prey[1] + d[1])
        return self._blocked_move(world, rng)


class LinearSmartPrey(LinearPrey):
    kind = "linear_smart"

    def _sidestep_candidates(self, world):
        if self.cfg.smart_blocked == "unoccupied":
            px, py = world.prey
            return [d for d in DIRS
                    if world.in_bounds((px + d[0], py + d[1])) and (px + d[0], py + d[1]) not in world.occupied]
        return world.legal_moves(world.prey)

    def _crowding(self, world, cell):
        return sum(1 for ox, oy in world.preds if max(abs(ox - cell[0]), abs(oy - cell[1])) <= 1)

    def _blocked_move(self, world, rng):
        moves = self._sidestep_candidates(world)
        if not moves or self.heading is None:
            return world.prey
        scored = [(_cos(d, self.heading), d) for d in moves]
        top = max(c for c, _ in scored)
        tied = [d for c, d in scored if c > top - 1e-9]
        mode = self.cfg.smart_blocked
        if mode == "tie_random":
            best = rng.choice(tied)
        elif mode == "tie_fewer_predators":
            px, py = world.prey
            best = min(tied, key=lambda d: self._crowding(world, (px + d[0], py + d[1])))
        else:
            best = tied[0]
        return (world.prey[0] + best[0], world.prey[1] + best[1])


PREY_TYPES = {
    "still": StillPrey,
    "random": RandomPrey,
    "linear": LinearPrey,
    "linear_smart": LinearSmartPrey,
}


def make_prey(kind, cfg=None):
    return PREY_TYPES[kind](cfg)

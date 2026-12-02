from .fitness import FitnessEvaluator, f_uniformity_eq6
from .geometry import DIRS, nearest_direction


class Subpopulation:

    def __init__(self, pop_size):
        self.pos = [None] * pop_size
        self.vel = [(0, 0)] * pop_size
        self.fit = [0.0] * pop_size
        self.pbest_pos = [None] * pop_size
        self.pbest_fit = [0.0] * pop_size
        self.gbest = 0
        self.real_still = 0


class CCPSOR:
    def __init__(self, world, cfg, rng, trace=None):
        self.world = world
        self.trace = trace
        self.n_noise_deadlock = 0
        self.n_noise_swarm = 0
        self.evals = 0
        self.evals_eq7 = 0
        self.cfg = cfg
        self.rng = rng
        self.ns = len(world.preds)
        self.subs = [Subpopulation(cfg.pop_size) for _ in range(self.ns)]
        self.swarm_still = 0
        r = cfg.vicinity_radius
        self._r = r
        for i, sp in enumerate(self.subs):
            sp.pos[0] = world.preds[i]
            self._reinit_virtual(sp, world.preds[i])

    def _clamp(self, p, centre):
        r = self._r
        w, h = self.world.width, self.world.height
        x = min(max(p[0], centre[0] - r, 0), centre[0] + r, w - 1)
        y = min(max(p[1], centre[1] - r, 0), centre[1] + r, h - 1)
        return (x, y)

    def _reinit_virtual(self, sp, centre):
        r = self._r
        w, h = self.world.width, self.world.height
        x0, x1 = max(centre[0] - r, 0), min(centre[0] + r, w - 1)
        y0, y1 = max(centre[1] - r, 0), min(centre[1] + r, h - 1)
        rnd = self.rng
        for j in range(1, len(sp.pos)):
            sp.pos[j] = (rnd.randint(x0, x1), rnd.randint(y0, y1))
            sp.vel[j] = rnd.choice(DIRS) if self.cfg.init_velocity == "random" else (0, 0)
            sp.pbest_pos[j] = None

    def _evaluate_all(self, sp, ev):
        for j, p in enumerate(sp.pos):
            f = ev(p)
            sp.fit[j] = f
            old = sp.pbest_pos[j]
            if self.cfg.pbest_inherit and old is not None:
                old_f = ev(old)
                if f <= old_f:
                    sp.pbest_pos[j] = p
                    sp.pbest_fit[j] = f
                else:
                    sp.pbest_fit[j] = old_f
            else:
                sp.pbest_pos[j] = p
                sp.pbest_fit[j] = f
        self._update_gbest(sp)

    def _update_gbest(self, sp):
        last = self.cfg.gbest_tie == "last"
        best = 0
        best_f = sp.fit[0]
        for j in range(1, len(sp.fit)):
            f = sp.fit[j]
            if f < best_f or (last and f == best_f):
                best, best_f = j, f
        sp.gbest = best

    def _random_step(self, i):
        world = self.world
        p = world.preds[i]
        if self.cfg.noise_radius > 1:
            r = self.cfg.noise_radius
            cells = [(x, y) for x in range(p[0] - r, p[0] + r + 1) for y in range(p[1] - r, p[1] + r + 1)
                     if world.in_bounds((x, y)) and (x, y) not in world.occupied]
            if not cells:
                return False
            world.move_predator(i, self.rng.choice(cells))
            return True
        moves = world.legal_moves(p)
        if not moves:
            return False
        d = self.rng.choice(moves)
        world.move_predator(i, (p[0] + d[0], p[1] + d[1]))
        return True

    def _sync_real(self, sp, i, ev):
        p = self.world.preds[i]
        sp.pos[0] = p
        sp.fit[0] = ev(p)
        sp.pbest_pos[0] = p
        sp.pbest_fit[0] = sp.fit[0]
        self._update_gbest(sp)

    def step(self):
        cfg, world, rnd, trace = self.cfg, self.world, self.rng, self.trace
        moved_any = False
        step_evals = step_eq7 = step_deadlock = 0
        swarm_fired = False

        for i, sp in enumerate(self.subs):
            others = [world.preds[k] for k in range(self.ns) if k != i]
            ev = FitnessEvaluator(world.prey, others, cfg.d_min, cfg.uniformity_mode,
                                  cfg.expanse_norm, cfg.std_ddof, cfg.degenerate_edge)
            real = world.preds[i]
            sp.pos[0] = real

            self._evaluate_all(sp, ev)

            gpos = sp.pos[sp.gbest]
            for j in range(1, cfg.pop_size):
                p, v, pb = sp.pos[j], sp.vel[j], sp.pbest_pos[j]
                r1x, r2x = rnd.random(), rnd.random()
                if cfg.r_mode == "axis":
                    r1y, r2y = rnd.random(), rnd.random()
                else:
                    r1y, r2y = r1x, r2x
                vx = cfg.w * v[0] + cfg.c1 * r1x * (pb[0] - p[0]) + cfg.c2 * r2x * (gpos[0] - p[0])
                vy = cfg.w * v[1] + cfg.c1 * r1y * (pb[1] - p[1]) + cfg.c2 * r2y * (gpos[1] - p[1])
                d = nearest_direction(vx, vy)
                new = self._clamp((p[0] + d[0], p[1] + d[1]), real)
                f = ev(new)
                sp.vel[j] = d
                if f <= sp.fit[j]:
                    sp.pos[j] = new
                    sp.fit[j] = f
                    if f < sp.pbest_fit[j]:
                        sp.pbest_pos[j] = new
                        sp.pbest_fit[j] = f
            self._update_gbest(sp)

            if len(set(sp.pos[1:])) < cfg.t_v:
                self._reinit_virtual(sp, real)
                self._evaluate_all(sp, ev)

            target = sp.pos[sp.gbest]
            moved = False
            if target != real:
                d = nearest_direction(target[0] - real[0], target[1] - real[1])
                if not world.legal(real, d) and cfg.illegal_step == "best_legal":
                    options = world.legal_moves(real)
                    if options:
                        d = min(options, key=lambda m: (target[0] - real[0] - m[0]) ** 2
                                + (target[1] - real[1] - m[1]) ** 2)
                        before = (target[0] - real[0]) ** 2 + (target[1] - real[1]) ** 2
                        after = (target[0] - real[0] - d[0]) ** 2 + (target[1] - real[1] - d[1]) ** 2
                        if after >= before:
                            d = (0, 0)
                if world.legal(real, d):
                    world.move_predator(i, (real[0] + d[0], real[1] + d[1]))
                    moved = True
            self._sync_real(sp, i, ev)
            sp.real_still = 0 if moved else sp.real_still + 1
            if trace:
                trace.event(i + 1, "move" if moved else "stay", real, world.preds[i])

            if sp.gbest == 0:
                self._reinit_virtual(sp, world.preds[i])
                self._evaluate_all(sp, ev)
            elif sp.real_still > cfg.deadlock_still:
                before_noise = world.preds[i]
                if self._random_step(i):
                    moved = True
                self._sync_real(sp, i, ev)
                sp.real_still = 0
                step_deadlock += 1
                if trace:
                    trace.event(i + 1, "noise_deadlock", before_noise, world.preds[i])

            moved_any = moved_any or moved
            step_evals += ev.evals
            step_eq7 += ev.evals_eq7

        self.swarm_still = 0 if moved_any else self.swarm_still + 1
        if self.swarm_still > cfg.swarm_still and not world.captured():
            swarm_fired = True
            for i in range(self.ns):
                before_noise = world.preds[i]
                self._random_step(i)
                self.subs[i].real_still = 0
                if trace:
                    trace.event(i + 1, "noise_swarm", before_noise, world.preds[i])
            self.swarm_still = 0

        self.n_noise_deadlock += step_deadlock
        self.n_noise_swarm += int(swarm_fired)
        self.evals += step_evals
        self.evals_eq7 += step_eq7
        if trace:
            team_zero = f_uniformity_eq6(world.prey, world.preds) < 1e-12
            trace.end_step(step_evals, step_eq7, step_deadlock, swarm_fired, team_zero)

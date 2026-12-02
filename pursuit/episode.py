import random
from dataclasses import dataclass, field

from .ccpsor import CCPSOR
from .config import Config
from .prey import make_prey
from .trace import Trace
from .world import World


@dataclass
class EpisodeResult:
    captured: bool
    steps: int
    history: list = field(default_factory=list)
    trace: object = None
    stats: dict = field(default_factory=dict)


def make_scenario(n_predators, seed, cfg):
    rnd = random.Random(seed)
    prey = (cfg.width // 2, cfg.height // 2)
    cells = [(x, y) for y in range(cfg.height) for x in range(cfg.width) if (x, y) != prey]
    return prey, rnd.sample(cells, n_predators)


def run_episode(prey_kind, n_predators, seed, cfg=None, record=False, trace=False):
    cfg = cfg or Config()
    prey_pos, pred_pos = make_scenario(n_predators, seed, cfg)
    world = World(cfg.width, cfg.height, prey_pos, pred_pos, cfg.diag_rule)
    prey = make_prey(prey_kind, cfg)
    prey_rng = random.Random(1_000_003 + seed)
    tr = Trace() if trace else None
    algo = CCPSOR(world, cfg, random.Random(2_000_003 + seed), tr)

    def stats():
        return {"noise_deadlock": algo.n_noise_deadlock, "noise_swarm": algo.n_noise_swarm,
                "evals": algo.evals, "evals_eq7": algo.evals_eq7}

    history = []
    if record:
        history.append((world.prey, list(world.preds)))
    if world.captured():
        return EpisodeResult(True, 0, history, tr, stats())

    for t in range(1, cfg.max_steps + 1):
        if tr:
            tr.begin_step(t)
        before = world.prey
        if prey_rng.random() < cfg.prey_move_prob:
            world.move_prey(prey.next_position(world, prey_rng))
        if tr:
            tr.event(0, "move" if world.prey != before else "stay", before, world.prey)
        algo.step()
        if record:
            history.append((world.prey, list(world.preds)))
        if world.captured():
            return EpisodeResult(True, t, history, tr, stats())
    return EpisodeResult(False, cfg.max_steps, history, tr, stats())

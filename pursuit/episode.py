import random
from dataclasses import dataclass, field

from .ccpsor import CCPSOR
from .config import Config
from .prey import make_prey
from .world import World


@dataclass
class EpisodeResult:
    captured: bool
    steps: int
    history: list = field(default_factory=list)


def make_scenario(n_predators, seed, cfg):
    rnd = random.Random(seed)
    prey = (cfg.width // 2, cfg.height // 2)
    cells = [(x, y) for y in range(cfg.height) for x in range(cfg.width) if (x, y) != prey]
    return prey, rnd.sample(cells, n_predators)


def run_episode(prey_kind, n_predators, seed, cfg=None, record=False):
    cfg = cfg or Config()
    prey_pos, pred_pos = make_scenario(n_predators, seed, cfg)
    world = World(cfg.width, cfg.height, prey_pos, pred_pos, cfg.diag_rule)
    prey = make_prey(prey_kind, cfg)
    prey_rng = random.Random(1_000_003 + seed)
    algo = CCPSOR(world, cfg, random.Random(2_000_003 + seed))

    history = []
    if record:
        history.append((world.prey, list(world.preds)))
    if world.captured():
        return EpisodeResult(True, 0, history)

    for t in range(1, cfg.max_steps + 1):
        if prey_rng.random() < cfg.prey_move_prob:
            world.move_prey(prey.next_position(world, prey_rng))
        algo.step()
        if record:
            history.append((world.prey, list(world.preds)))
        if world.captured():
            return EpisodeResult(True, t, history)
    return EpisodeResult(False, cfg.max_steps, history)

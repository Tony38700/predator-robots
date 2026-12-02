import dataclasses
import random

from pursuit.ccpsor import CCPSOR
from pursuit.config import Config
from pursuit.world import World

PREY = (13, 94)
PREDATORS = [(13, 92), (11, 93), (15, 92), (14, 92), (12, 95), (13, 95),
             (12, 92), (12, 93), (14, 95), (12, 94), (14, 94), (14, 93)]
GAP = (13, 93)
SEEDS = range(60)


def capture_rate(cfg):
    done = 0
    for seed in SEEDS:
        world = World(150, 150, PREY, list(PREDATORS), cfg.diag_rule)
        CCPSOR(world, cfg, random.Random(seed)).step()
        done += world.captured()
    return done / len(SEEDS)


def test_the_scenario_is_one_move_from_capture():
    world = World(150, 150, PREY, list(PREDATORS), "either")
    free = [c for c in world.orthogonal_neighbours(PREY) if c not in PREDATORS]
    assert free == [GAP]


def test_blocked_steps_freeze_the_swarm_unless_the_best_legal_step_is_taken():
    base = dataclasses.replace(Config(), width=150, height=150)
    default = capture_rate(base)
    best_legal = capture_rate(dataclasses.replace(base, illegal_step="best_legal"))
    assert default < 0.4
    assert best_legal > 0.8

import random

import pytest

from pursuit.config import Config
from pursuit.episode import make_scenario, run_episode
from pursuit.prey import make_prey
from pursuit.world import World


def world(prey, preds, w=30, h=30):
    return World(w, h, prey, preds)


def test_still_prey_never_moves():
    w = world((15, 15), [(3, 3)])
    assert make_prey("still").next_position(w, random.Random(1)) == (15, 15)


def test_random_prey_moves_to_a_legal_neighbour():
    w = world((15, 15), [(3, 3)])
    prey = make_prey("random")
    rnd = random.Random(2)
    seen = set()
    for _ in range(200):
        p = prey.next_position(w, rnd)
        assert max(abs(p[0] - 15), abs(p[1] - 15)) == 1
        seen.add(p)
    assert len(seen) == 8


def test_linear_prey_runs_away_from_the_crowd_and_keeps_its_heading():
    w = world((15, 15), [(5, 14), (5, 15), (5, 16)])
    prey = make_prey("linear")
    p1 = prey.next_position(w, random.Random(0))
    assert p1[0] > 15 or p1[1] != 15
    heading = prey.heading
    w.move_prey(p1)
    p2 = prey.next_position(w, random.Random(0))
    assert prey.heading == heading
    assert (p2[0] - p1[0], p2[1] - p1[1]) == heading


def test_linear_prey_waits_when_blocked_smart_prey_sidesteps():
    w = world((15, 15), [(15, 14), (3, 3)])
    lin = make_prey("linear")
    lin.heading = (0, -1)
    lin._update_heading = lambda world: None
    assert lin.next_position(w, random.Random(0)) == (15, 15)
    w = world((15, 15), [(15, 14), (3, 3)])
    smart = make_prey("linear_smart")
    smart.heading = (0, -1)
    smart._update_heading = lambda world: None
    nxt = smart.next_position(w, random.Random(0))
    assert nxt == (16, 15)
    assert smart.heading == (0, -1)


def test_smart_prey_fig12_case_diagonal_heading_blocked_by_an_orthogonal_predator():
    w = world((15, 15), [(16, 15), (3, 3)])
    smart = make_prey("linear_smart")
    smart.heading = (1, 1)
    smart._update_heading = lambda world: None
    assert smart.next_position(w, random.Random(0)) == (15, 16)
    assert smart.heading == (1, 1)


def test_heading_ties_first_in_order_is_deterministic():
    import dataclasses
    cfg = dataclasses.replace(Config(), heading_tie="first")
    w = world((15, 15), [(5, 5)])
    headings = set()
    for seed in range(20):
        prey = make_prey("linear", cfg)
        prey.next_position(w, random.Random(seed))
        headings.add(prey.heading)
    assert headings == {(0, -1)}


def test_heading_ties_random_uses_all_empty_directions():
    w = world((15, 15), [(5, 5)])
    headings = set()
    for seed in range(200):
        prey = make_prey("linear", Config())
        prey.next_position(w, random.Random(seed))
        headings.add(prey.heading)
    assert (-1, -1) not in headings
    assert len(headings) == 7


def test_linear_prey_recomputes_heading_only_on_an_edge():
    w = world((15, 15), [(5, 5)])
    prey = make_prey("linear")
    prey.next_position(w, random.Random(0))
    first = prey.heading
    w.move_prey((16, 16))
    prey._choose_heading = lambda world: (0, 1) if first != (0, 1) else (1, 0)
    prey.next_position(w, random.Random(0))
    assert prey.heading == first
    w.move_prey((29, 16))
    prey.next_position(w, random.Random(0))
    assert prey.heading != first


def test_scenario_is_deterministic_and_prey_independent():
    cfg = Config()
    a = make_scenario(8, 3, cfg)
    assert a == make_scenario(8, 3, cfg)
    assert a != make_scenario(8, 4, cfg)
    prey, preds = a
    assert prey == (15, 15)
    assert len(set(preds)) == 8 and prey not in preds
    assert all(0 <= x < 30 and 0 <= y < 30 for x, y in preds)


def test_episode_is_deterministic():
    r1 = run_episode("random", 4, 5)
    r2 = run_episode("random", 4, 5)
    assert (r1.captured, r1.steps) == (r2.captured, r2.steps)


@pytest.mark.parametrize("prey_kind", ["still", "random", "linear", "linear_smart"])
def test_episode_invariants(prey_kind):
    cfg = Config()
    res = run_episode(prey_kind, 8, 11, cfg, record=True)
    assert res.captured
    prev = None
    for prey, preds in res.history:
        robots = [prey] + preds
        assert len(set(robots)) == len(robots)
        assert all(0 <= x < cfg.width and 0 <= y < cfg.height for x, y in robots)
        if prev:
            pprey, ppreds = prev
            assert max(abs(prey[0] - pprey[0]), abs(prey[1] - pprey[1])) <= 1
            for a, b in zip(ppreds, preds):
                assert max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1
        prev = (prey, preds)


def test_still_prey_is_captured_with_a_valid_encirclement():
    res = run_episode("still", 4, 1, Config(), record=True)
    assert res.captured
    prey, preds = res.history[-1]
    expected = {(prey[0] + dx, prey[1] + dy) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))}
    assert set(preds) == expected

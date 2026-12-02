import dataclasses

from pursuit.config import Config
from pursuit.episode import make_scenario, run_episode
from pursuit.fitness import FitnessEvaluator
from tests.test_fitness import FIG6A, PREY


def test_tracing_does_not_change_the_run():
    for kind in ("still", "random", "linear", "linear_smart"):
        a = run_episode(kind, 8, 5)
        b = run_episode(kind, 8, 5, trace=True)
        assert (a.captured, a.steps, a.stats) == (b.captured, b.steps, b.stats)


def test_events_replay_to_the_recorded_positions():
    cfg = Config()
    res = run_episode("linear_smart", 6, 3, cfg, record=True, trace=True)
    prey, preds = make_scenario(6, 3, cfg)
    pos = {0: prey, **{i + 1: p for i, p in enumerate(preds)}}
    by_step = {}
    for t, order, robot, kind, xf, yf, xt, yt in res.trace.events:
        assert pos[robot] == (xf, yf)
        pos[robot] = (xt, yt)
        by_step.setdefault(t, []).append(robot)
    final_prey, final_preds = res.history[-1]
    assert pos[0] == final_prey
    assert [pos[i + 1] for i in range(6)] == final_preds
    for robots in by_step.values():
        assert robots[0] == 0


def test_one_regular_event_per_robot_per_step():
    res = run_episode("still", 4, 2, trace=True)
    for t in range(1, res.steps + 1):
        robots = [e[2] for e in res.trace.events if e[0] == t and not e[3].startswith("noise")]
        assert robots == [0, 1, 2, 3, 4]
    assert len(res.trace.steps) == res.steps


def test_noise_events_match_the_counters():
    cfg = dataclasses.replace(Config(), deadlock_still=0, swarm_still=0)
    res = run_episode("random", 4, 1, cfg, trace=True)
    kinds = [e[3] for e in res.trace.events]
    assert kinds.count("noise_deadlock") == res.stats["noise_deadlock"]
    assert sum(1 for e in res.trace.events if e[3] == "noise_swarm") == res.stats["noise_swarm"] * 4


def test_evaluator_counts_the_switch_to_eq7():
    others = FIG6A[:-1]
    candidate = FIG6A[-1]
    ev = FitnessEvaluator(PREY, others, mode="switch")
    ev(candidate)
    assert ev.evals == 1 and ev.evals_eq7 == 1
    ev(candidate)
    assert ev.evals == 1
    eq6 = FitnessEvaluator(PREY, others, mode="eq6")
    eq6(candidate)
    assert eq6.evals_eq7 == 0

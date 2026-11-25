import math
import random

import pytest

from pursuit.fitness import (FitnessEvaluator, bins_2x2, bins_3x3, f_closure, f_expanse,
                             f_repel, f_uniformity, f_uniformity_eq6, f_uniformity_eq7,
                             team_fitness)

PREY = (10, 10)


FIG5B = [(10, 9), (9, 10), (11, 10), (10, 11)]
FIG6A = [(9, 9), (11, 9), (10, 11), (10, 12)]


def test_fig5b_bins_all_one():
    assert bins_2x2(PREY, FIG5B) == [1.0, 1.0, 1.0, 1.0]
    assert f_uniformity_eq6(PREY, FIG5B) == 0.0


def test_fig6a_eq6_is_fooled_eq7_is_not():
    assert bins_2x2(PREY, FIG6A) == [1.0, 1.0, 1.0, 1.0]
    assert f_uniformity_eq6(PREY, FIG6A) == 0.0
    axial, diagonal = bins_3x3(PREY, FIG6A)
    assert axial == [0, 0, 0, 2]
    assert diagonal == [1, 1, 0, 0]
    assert f_uniformity_eq7(PREY, FIG6A) > 0.5


def test_switch_mode_uses_eq7_only_when_eq6_is_zero():
    assert f_uniformity(PREY, FIG6A, "switch") == f_uniformity_eq7(PREY, FIG6A)
    assert f_uniformity(PREY, FIG5B, "switch") == 0.0
    skew = [(9, 9), (8, 9), (9, 8), (10, 8)]
    assert f_uniformity(PREY, skew, "switch") == f_uniformity_eq6(PREY, skew) > 0


def test_bins_3x3_axial_and_diagonal_encirclements():
    assert f_uniformity_eq7(PREY, FIG5B) == 0.0
    assert f_uniformity_eq7(PREY, [(9, 9), (11, 9), (9, 11), (11, 11)]) == 0.0


def test_half_counting_on_split_lines():
    assert bins_2x2(PREY, [(10, 5)]) == [0.5, 0.5, 0.0, 0.0]


def test_f_repel():
    assert f_repel(5.0, 1.0) == 1.0
    assert f_repel(1.0, 1.0) == 1.0
    assert f_repel(0.0, 1.0) == pytest.approx(math.exp(2.0))


def test_f_closure_and_expanse():
    ring = [(8, 8), (12, 8), (12, 12), (8, 12)]
    assert f_closure(PREY, ring) == 0.0
    assert f_closure(PREY, [(8, 8), (9, 8), (12, 8), (9, 9)]) == 1.0
    assert f_expanse(PREY, [(10, 11), (10, 9)]) == pytest.approx(1.0)
    assert f_expanse(PREY, [(13, 14)]) == pytest.approx(5.0)


def test_better_encirclement_has_lower_fitness():
    capture = team_fitness(PREY, FIG5B[:3], FIG5B[3])
    far = team_fitness(PREY, [(0, 0), (1, 0), (2, 0)], (3, 0))
    assert capture < far
    assert capture == pytest.approx(1.0)


def test_collision_penalty_and_prey_cell():
    others = [(5, 5), (7, 7)]
    assert team_fitness(PREY, others, (5, 5)) > team_fitness(PREY, others, (5, 6))
    assert team_fitness(PREY, others, PREY) == math.inf


@pytest.mark.parametrize("mode", ["switch", "eq6", "eq7"])
def test_fast_evaluator_matches_reference(mode):
    rnd = random.Random(7)
    for _ in range(200):
        n = rnd.randint(1, 8)
        others = [(rnd.randint(0, 20), rnd.randint(0, 20)) for _ in range(n)]
        cand = (rnd.randint(0, 20), rnd.randint(0, 20))
        ev = FitnessEvaluator(PREY, others, 1.0, mode)
        assert ev(cand) == pytest.approx(team_fitness(PREY, others, cand, 1.0, mode))

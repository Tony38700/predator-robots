import pytest

from pursuit.geometry import DIRS, convex_hull, inconv, nearest_direction
from pursuit.world import World


@pytest.mark.parametrize("v,expected", [
    ((0, -5), (0, -1)),
    ((3, 0.2), (1, 0)),
    ((2, 2), (1, 1)),
    ((-1, 1.2), (-1, 1)),
    ((0.0, 0.0), (0, 0)),
])
def test_nearest_direction(v, expected):
    assert nearest_direction(*v) == expected


def test_nearest_direction_always_a_unit_step():
    for x in range(-4, 5):
        for y in range(-4, 5):
            d = nearest_direction(x, y)
            assert d == (0, 0) if (x, y) == (0, 0) else d in DIRS


SQUARE = convex_hull([(0, 0), (4, 0), (4, 4), (0, 4), (2, 2)])


def test_hull_drops_interior_and_collinear_points():
    assert sorted(SQUARE) == [(0, 0), (0, 4), (4, 0), (4, 4)]
    assert len(convex_hull([(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)])) == 4


def test_inconv_inside_edge_outside():
    assert inconv((2, 2), SQUARE) == 0.0
    assert inconv((2, 0), SQUARE) == 0.5
    assert inconv((0, 0), SQUARE) == 0.5
    assert inconv((5, 2), SQUARE) == 1.0
    assert inconv((4, 5), SQUARE) == 1.0


def test_inconv_degenerate_hulls():
    assert inconv((1, 1), convex_hull([])) == 1.0
    assert inconv((1, 1), convex_hull([(1, 1)])) == 0.5
    assert inconv((2, 2), convex_hull([(1, 1)])) == 1.0
    seg = convex_hull([(0, 0), (4, 4), (2, 2)])
    assert inconv((3, 3), seg) == 0.5
    assert inconv((5, 5), seg) == 1.0
    assert inconv((3, 2), seg) == 1.0


def make(prey, preds, w=10, h=10):
    return World(w, h, prey, preds)


def test_moves_stay_on_the_map():
    w = make((5, 5), [(0, 0)])
    assert not w.legal((0, 0), (-1, 0))
    assert not w.legal((0, 0), (-1, -1))
    assert w.legal((0, 0), (1, 1))


def test_cannot_enter_occupied_cell():
    w = make((5, 5), [(4, 5)])
    assert not w.legal((4, 5), (1, 0))
    w = make((5, 5), [(4, 5), (4, 4)])
    assert not w.legal((4, 5), (0, -1))


def test_diagonal_blocked_by_orthogonal_obstacle():
    w = make((5, 5), [(4, 5), (6, 9)])
    assert not w.legal((4, 5), (1, -1))
    assert w.legal((4, 5), (-1, -1))


def test_capture_open_field_needs_four():
    w = make((5, 5), [(5, 4), (4, 5), (6, 5)])
    assert not w.captured()
    w = make((5, 5), [(5, 4), (4, 5), (6, 5), (5, 6)])
    assert w.captured()


def test_capture_edge_needs_three_fig3b():
    w = make((0, 5), [(0, 4), (1, 5), (0, 6)])
    assert w.captured()


def test_capture_corner_needs_two_fig3c():
    w = make((0, 9), [(0, 8), (1, 9)])
    assert w.captured()
    w = make((0, 9), [(0, 8), (1, 8)])
    assert not w.captured()


def test_robots_must_start_on_distinct_cells():
    with pytest.raises(ValueError):
        make((5, 5), [(5, 5)])
    with pytest.raises(ValueError):
        make((5, 5), [(1, 1), (1, 1)])

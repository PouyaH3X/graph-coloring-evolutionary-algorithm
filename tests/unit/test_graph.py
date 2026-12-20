import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.graph import (
    interference_matrix,
    ranges_overlap,
)


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ((1, 4), (3, 6), True),    # partial overlap
        ((1, 10), (4, 7), True),   # nested
        ((1, 4), (4, 6), False),   # end == start: no overlap (project rule)
        ((4, 6), (1, 4), False),   # same, other order
        ((1, 2), (3, 4), False),   # disjoint
        ((2, 5), (2, 5), True),    # identical
    ],
)
def test_ranges_overlap(a, b, expected):
    assert ranges_overlap(a, b) is expected


def _edges(m_g):
    i, j = np.nonzero(np.triu(m_g, k=1))
    return {(int(a) + 1, int(b) + 1) for a, b in zip(i, j)}


def test_matrix_is_symmetric_with_empty_diagonal():
    m_g = interference_matrix([(2, 7), (1, 4), (5, 8), (3, 6)])

    assert np.array_equal(m_g, m_g.T)
    assert not m_g.diagonal().any()


def test_sample_input_4_edges():
    m_g = interference_matrix([(2, 7), (1, 4), (5, 8), (3, 6)])

    assert _edges(m_g) == {(1, 2), (1, 3), (1, 4), (2, 4), (3, 4)}


def test_sample_input_3_edges():
    ranges = [(1, 2), (3, 4), (9, 10), (11, 12), (1, 6), (7, 12), (5, 8)]

    assert _edges(interference_matrix(ranges)) == {
        (1, 5), (2, 5), (3, 6), (4, 6), (5, 7), (6, 7)
    }


def test_nested_ranges_give_complete_graph():
    m_g = interference_matrix([(1, 10), (2, 9), (3, 8), (4, 7), (5, 6)])

    assert m_g.sum() == 5 * 4


def test_chain_of_ranges_gives_path():
    ranges = [(1, 4), (3, 6), (5, 8), (7, 10)]

    assert _edges(interference_matrix(ranges)) == {(1, 2), (2, 3), (3, 4)}


def test_single_variable():
    assert interference_matrix([(1, 2)]).shape == (1, 1)

import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.operators.mutation import (
    conflict_mutation,
    conflicting_vertices,
    random_reset_mutation,
)


def test_rate_zero_changes_nothing():
    ch = np.array([1, 2, 3, 1])

    child = random_reset_mutation(ch, 0.0, 1, 3, np.random.default_rng(0))

    assert np.array_equal(child, ch)


def test_rate_one_changes_every_gene_and_stays_in_range():
    ch = np.array([1, 2, 3, 1, 2, 3])

    child = random_reset_mutation(ch, 1.0, 1, 3, np.random.default_rng(0))

    assert np.all(child != ch)
    assert np.all((child >= 1) & (child <= 3))


def test_reset_can_reach_every_other_color():
    rng = np.random.default_rng(1)
    seen = {int(random_reset_mutation(np.array([2]), 1.0, 0, 3, rng)[0]) for _ in range(200)}

    assert seen == {0, 1, 3}


def test_single_color_cannot_mutate():
    ch = np.array([1, 1])

    assert np.array_equal(random_reset_mutation(ch, 1.0, 1, 1, np.random.default_rng(0)), ch)


def test_mutation_does_not_modify_input():
    ch = np.array([1, 2, 3])

    random_reset_mutation(ch, 1.0, 1, 3, np.random.default_rng(0))

    assert ch.tolist() == [1, 2, 3]


def test_conflicting_vertices(triangle_matrix):
    assert conflicting_vertices(np.array([1, 1, 2]), triangle_matrix).tolist() == [0, 1]
    assert conflicting_vertices(np.array([1, 2, 3]), triangle_matrix).size == 0


def test_spilled_vertices_are_not_conflicting(triangle_matrix):
    assert conflicting_vertices(np.array([0, 0, 1]), triangle_matrix).size == 0


def test_conflict_mutation_repairs_triangle(triangle_matrix):
    # V1 and V2 clash; the only register free of neighbours is 3
    child = conflict_mutation(np.array([1, 1, 2]), triangle_matrix, 3, np.random.default_rng(0))

    assert sorted(child.tolist()) == [1, 2, 3]


def test_conflict_mutation_leaves_valid_coloring_alone(triangle_matrix):
    ch = np.array([1, 2, 3])

    assert np.array_equal(conflict_mutation(ch, triangle_matrix, 3, np.random.default_rng(0)), ch)


@pytest.mark.parametrize("seed", range(5))
def test_conflict_mutation_never_increases_conflicts(disconnected_matrix, seed):
    rng = np.random.default_rng(seed)
    ch = np.array([1, 1, 2, 2])

    child = conflict_mutation(ch, disconnected_matrix, 2, rng)

    assert conflicting_vertices(child, disconnected_matrix).size < 4


# merge_mutation

def _path_matrix():
    # V1-V2-V3-V4-V5 path: 2-colourable, so merging never forces a clash here
    m_g = np.zeros((5, 5), dtype=int)
    for i in range(4):
        m_g[i, i + 1] = m_g[i + 1, i] = 1
    return m_g


@pytest.mark.parametrize("seed", range(10))
def test_merge_reduces_used_registers_by_one(seed):
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    ch = np.array([1, 2, 3, 4, 5])

    child = merge_mutation(ch, _path_matrix(), np.random.default_rng(seed))

    assert len(set(child.tolist())) == 4


@pytest.mark.parametrize("ch", [[1, 1, 1, 1, 1], [3, 3, 3, 3, 3], [0, 0, 0, 0, 0], [0, 2, 0, 2, 2]])
def test_merge_unchanged_with_fewer_than_two_registers(ch):
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    ch = np.array(ch)

    child = merge_mutation(ch, _path_matrix(), np.random.default_rng(0))

    assert np.array_equal(child, ch)


@pytest.mark.parametrize("seed", range(10))
def test_merge_does_not_touch_spilled_genes(seed):
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    ch = np.array([1, 0, 2, 0, 3])

    child = merge_mutation(ch, _path_matrix(), np.random.default_rng(seed))

    assert np.array_equal(child == 0, ch == 0)
    assert len(set(child[child != 0].tolist())) == 2


def test_merge_does_not_modify_input():
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    ch = np.array([1, 2, 3, 1, 2])
    original = ch.copy()

    child = merge_mutation(ch, _path_matrix(), np.random.default_rng(0))

    assert np.array_equal(ch, original)
    assert child is not ch


@pytest.mark.parametrize("seed", range(10))
def test_merge_values_stay_among_used_registers(seed):
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    ch = np.array([2, 4, 2, 7, 4])

    child = merge_mutation(ch, _path_matrix(), np.random.default_rng(seed))

    assert set(child.tolist()) <= {2, 4, 7}


def test_merge_prefers_register_without_clash():
    from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

    # only two registers in use: merging leaves a single one
    m_g = _path_matrix()
    ch = np.array([1, 2, 1, 2, 1])

    child = merge_mutation(ch, m_g, np.random.default_rng(0))

    assert len(set(child.tolist())) == 1

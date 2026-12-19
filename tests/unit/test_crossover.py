import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.operators.crossover import (
    one_point_crossover,
    uniform_crossover,
)

CROSSOVERS = [uniform_crossover, one_point_crossover]


@pytest.mark.parametrize("crossover", CROSSOVERS)
def test_children_take_each_gene_from_one_parent(crossover):
    rng = np.random.default_rng(0)
    p1 = np.array([1, 1, 1, 1, 1, 1])
    p2 = np.array([2, 2, 2, 2, 2, 2])

    c1, c2 = crossover(p1, p2, rng)

    # at every position the two children hold the two parents' genes
    assert np.array_equal(np.sort(np.stack([c1, c2]), axis=0), np.stack([p1, p2]))


@pytest.mark.parametrize("crossover", CROSSOVERS)
def test_parents_are_not_modified(crossover):
    p1 = np.array([1, 2, 3, 4])
    p2 = np.array([4, 3, 2, 1])

    crossover(p1, p2, np.random.default_rng(0))

    assert p1.tolist() == [1, 2, 3, 4] and p2.tolist() == [4, 3, 2, 1]


def test_one_point_children_are_a_prefix_and_a_suffix():
    p1 = np.array([1, 1, 1, 1, 1])
    p2 = np.array([2, 2, 2, 2, 2])

    c1, _ = one_point_crossover(p1, p2, np.random.default_rng(3))

    cut = int(np.argmax(c1 == 2))
    assert 1 <= cut <= 4
    assert np.all(c1[:cut] == 1) and np.all(c1[cut:] == 2)


@pytest.mark.parametrize("crossover", CROSSOVERS)
def test_single_gene_parents(crossover):
    c1, c2 = crossover(np.array([1]), np.array([2]), np.random.default_rng(0))

    assert sorted([c1.tolist(), c2.tolist()]) == [[1], [2]]


@pytest.mark.parametrize("crossover", CROSSOVERS)
def test_parents_of_different_length_are_rejected(crossover):
    with pytest.raises(ValueError):
        crossover(np.array([1, 2]), np.array([1, 2, 3]), np.random.default_rng(0))

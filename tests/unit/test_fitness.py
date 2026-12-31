
import numpy as np
import pytest

# Basic Fitness Tests - K3


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 2, 3], 0),
        ([1, 1, 2], 1),
        ([1, 1, 1], 3),
        ([1, 2, 1], 1),
    ],
)
def test_count_conflicts(fitness_evaluator, chromosome, expected):
    chromosome = np.array(chromosome)

    result = fitness_evaluator._of1(chromosome)

    assert result == expected


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 2, 3], 3),
        ([1, 1, 2], 2),
        ([1, 1, 1], 1),
        ([1, 2, 3, 4], 4),
    ],
)
def test_count_used_colors(fitness_evaluator, chromosome, expected):
    chromosome = np.array(chromosome)

    result = fitness_evaluator._of2(chromosome)

    assert result == expected


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 2, 3], 0.2),
        ([1, 1, 2], 0.3666666667),
        ([1, 1, 1], 0.8),
    ],
)
def test_objective(fitness_evaluator, chromosome, expected):
    chromosome = np.array(chromosome)

    result = fitness_evaluator.objective(chromosome)

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 2, 3], 0.8333333333),
        ([1, 1, 2], 0.7317073171),
        ([1, 1, 1], 0.5555555556),
    ],
)
def test_fitness(fitness_evaluator, chromosome, expected):
    chromosome = np.array(chromosome)

    result = fitness_evaluator.fitness(chromosome)

    assert result == pytest.approx(expected)


def test_valid_coloring_has_higher_fitness(fitness_evaluator):
    valid = np.array([1, 2, 3])
    invalid = np.array([1, 1, 1])

    assert fitness_evaluator.fitness(valid) > fitness_evaluator.fitness(invalid)


# Single Vertex Graph Tests

def test_single_vertex_has_zero_conflicts(single_vertex_evaluator):
    assert single_vertex_evaluator._of1([1]) == 0


def test_single_vertex_uses_one_color(single_vertex_evaluator):
    assert single_vertex_evaluator._of2([1]) == 1


def test_single_vertex_objective(single_vertex_evaluator):
    assert single_vertex_evaluator.objective([1]) == 0


def test_single_vertex_fitness(single_vertex_evaluator):
    assert single_vertex_evaluator.fitness([1]) == 1


# Empty Graph Tests

@pytest.mark.parametrize(
    "chromosome",
    [
        [1, 1, 1, 1],
        [1, 2, 3, 4],
        [2, 2, 3, 1],
    ],
)
def test_empty_graph_has_zero_conflicts(
    empty_graph_evaluator,
    chromosome,
):
    assert empty_graph_evaluator._of1(chromosome) == 0


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 1, 1, 1], 0.0),
        ([1, 2, 3, 4], 0.2),
    ],
)
def test_empty_graph_objective(
    empty_graph_evaluator,
    chromosome,
    expected,
):
    result = empty_graph_evaluator.objective(chromosome)

    assert result == pytest.approx(expected)


# Disconnected Graph Tests


def test_disconnected_graph_counts_conflicts(
    disconnected_graph_evaluator,
):
    chromosome = [1, 1, 2, 3]

    assert disconnected_graph_evaluator._of1(chromosome) == 1


def test_disconnected_graph_detects_conflict_in_second_component(
    disconnected_graph_evaluator,
):
    chromosome = [1, 2, 3, 3]

    assert disconnected_graph_evaluator._of1(chromosome) == 1


def test_disconnected_graph_without_conflicts(
    disconnected_graph_evaluator,
):
    chromosome = [1, 2, 1, 2]

    assert disconnected_graph_evaluator._of1(chromosome) == 0


# Two Vertex Graph Tests


@pytest.mark.parametrize(
    "chromosome, expected",
    [
        ([1, 1], 1),
        ([1, 2], 0),
        ([2, 2], 1),
    ],
)
def test_two_vertex_conflicts(
    two_vertex_evaluator,
    chromosome,
    expected,
):
    assert two_vertex_evaluator._of1(chromosome) == expected


def test_two_vertices_use_two_colors(two_vertex_evaluator):
    assert two_vertex_evaluator._of2([1, 2]) == 2


# Input Validation Tests


@pytest.mark.parametrize(
    "chromosome",
    [
        [],
        [1, 2],
        [1, 2, 3, 4, 5],
    ],
)
def test_invalid_chromosome_length(
    empty_graph_evaluator,
    chromosome,
):
    with pytest.raises(ValueError):
        empty_graph_evaluator.objective(chromosome)


# Spill (register R0 = color 0) Tests


def test_spilled_vertices_are_never_in_conflict(fitness_evaluator):
    assert fitness_evaluator._of1(np.array([0, 0, 1])) == 0


def test_spilled_vertices_do_not_count_as_colors(fitness_evaluator):
    assert fitness_evaluator._of2(np.array([0, 1, 2])) == 2


def test_spill_count(fitness_evaluator):
    assert fitness_evaluator._of3(np.array([0, 0, 1])) == 2


def test_spill_penalty_added_to_objective(triangle_matrix):
    from graph_coloring_evolutionary_algorithm.fitness import Evalute_Fitness

    evaluator = Evalute_Fitness(triangle_matrix, 2, 3, alpha=0.8, beta=0.2, gamma=0.3)
    # 0 conflicts, 2 colors -> 0.2 * 1/2; 1 of 3 spilled -> 0.3 * 1/3
    assert evaluator.objective(np.array([0, 1, 2])) == pytest.approx(0.2)

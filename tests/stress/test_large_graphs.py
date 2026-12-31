"""Large graphs, checked against exact answers.

Tests marked xfail reproduce known bugs. They are strict: once a bug is fixed the
test reports XPASS(strict) as a failure, and its marker should then be removed.
See the real failures with:  uv run pytest tests/stress --runxfail
"""

from itertools import combinations
from pathlib import Path

import numpy as np
import pytest

from benchmarks import graphs
from graph_coloring_evolutionary_algorithm import genetic_algorithm
from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.fitness import Evalute_Fitness
from graph_coloring_evolutionary_algorithm.genetic_algorithm import run_ga
from graph_coloring_evolutionary_algorithm.graph import ranges_overlap
from graph_coloring_evolutionary_algorithm.io.input_file import read_problem
from graph_coloring_evolutionary_algorithm.operators.crossover import gpx_crossover
from graph_coloring_evolutionary_algorithm.operators.mutation import merge_mutation

INPUT5 = Path(__file__).resolve().parents[2] / "docs" / "examples" / "input5.txt"
SEEDS = (0, 1)

mutation_bug = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="mutation_rate=0.05 is per gene, so the damage per child grows with n",
)
merge_bug = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="merge_mutation moves the whole register to one target, not vertex by vertex",
)
spill_weight_bug = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="spill term is divided by max_colors, so it is no longer at most gamma",
)


def _solve(ranges, m, seed, allow_spill=False, **config):
    return run_ga(graphs.matrix(ranges), m, GAConfig(seed=seed, **config), allow_spill=allow_spill)


# The checks themselves: exact values and the graph builder

@pytest.mark.parametrize("dense", [False, True])
@pytest.mark.parametrize("n", [50, 400])
def test_reference_coloring_is_valid_and_uses_the_minimum(n, dense):
    ranges = graphs.random_ranges(n, 100, dense)
    colors = graphs.optimal_coloring(ranges)
    i, j = np.nonzero(np.triu(graphs.matrix(ranges), 1))

    assert not np.any(colors[i] == colors[j])
    assert len(set(colors.tolist())) == graphs.min_registers(ranges)


@pytest.mark.parametrize("seed", range(5))
def test_reference_spill_count_matches_brute_force(seed):
    ranges = graphs.random_ranges(10, seed)
    m = 2
    fewest = next(
        k for k in range(11)
        if any(
            graphs.min_registers(list(kept)) <= m if kept else True
            for kept in combinations(ranges, 10 - k)
        )
    )

    assert graphs.min_spills(ranges, m) == fewest


def test_interference_matrix_is_correct_for_500_variables():
    ranges = graphs.random_ranges(500, 0)
    m_g = graphs.matrix(ranges)
    pairs = np.random.default_rng(0).integers(0, 500, size=(3000, 2))

    assert np.array_equal(m_g, m_g.T) and not m_g.diagonal().any()
    assert all(m_g[a, b] == ranges_overlap(ranges[a], ranges[b]) for a, b in pairs if a != b)


# Finding a valid allocation

@mutation_bug
@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("dense", [False, True])
def test_default_settings_solve_200_variables(dense, seed):
    ranges = graphs.random_ranges(200, 100 + seed, dense)

    result = _solve(ranges, graphs.min_registers(ranges) + 3, seed)

    assert result.success, f"{result.conflicts} conflicts after {result.generations_run} generations"


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("dense", [False, True])
def test_mutation_rate_1_over_n_solves_200_variables(dense, seed):
    """Control for the test above: same graphs and seeds, only mutation_rate differs."""
    ranges = graphs.random_ranges(200, 100 + seed, dense)

    result = _solve(ranges, graphs.min_registers(ranges) + 3, seed, mutation_rate=1 / 200)

    assert result.success


@pytest.mark.parametrize("rate", [
    pytest.param(None, marks=mutation_bug, id="default"),
    pytest.param(1 / 80, id="1/n"),
])
def test_complete_graph_of_80(rate):
    config = {} if rate is None else {"mutation_rate": rate}

    result = run_ga(graphs.complete_matrix(80), 80, GAConfig(seed=0, **config))

    assert result.success


@pytest.mark.parametrize("rate", [
    pytest.param(None, marks=mutation_bug, id="default"),
    pytest.param(1 / 200, id="1/n"),
])
def test_r0_mode_gives_a_valid_allocation_for_200_variables(rate):
    ranges = graphs.random_ranges(200, 100)
    config = {} if rate is None else {"mutation_rate": rate}

    result = _solve(ranges, graphs.min_registers(ranges) - 3, 0, allow_spill=True, **config)

    assert result.valid


# Using few registers

@pytest.mark.parametrize("rate", [
    pytest.param(None, marks=mutation_bug, id="default"),
    pytest.param(1 / 100, id="1/n"),
])
@pytest.mark.parametrize("seed", SEEDS)
def test_input5_uses_two_registers(seed, rate):
    problem = read_problem(INPUT5)
    config = {} if rate is None else {"mutation_rate": rate}

    result = _solve(problem.live_ranges, 10, seed, **config)

    assert result.success
    assert result.registers_used == 2


@mutation_bug
def test_many_spare_registers_are_not_wasted():
    ranges = graphs.random_ranges(100, 100)

    result = _solve(ranges, 100, 0)

    assert result.success
    assert result.registers_used <= 2 * graphs.min_registers(ranges)


# Causes, one operator at a time

@mutation_bug
def test_children_of_a_valid_coloring_stay_close_to_valid(monkeypatch):
    """Start the whole population at a valid coloring and look one generation on."""
    ranges = graphs.random_ranges(400, 100)
    start = graphs.optimal_coloring(ranges)
    monkeypatch.setattr(
        genetic_algorithm, "init_population", lambda size, *_: [start.copy() for _ in range(size)]
    )

    result = _solve(ranges, int(start.max()) + 3, 0, generations=2, merge_mutation_rate=0.0)

    mean_conflicts = result.history.mean_objective[1] / GAConfig().alpha
    assert mean_conflicts < 2


@merge_bug
@pytest.mark.parametrize("seed", range(5))
def test_merge_moves_each_variable_to_its_own_best_register(seed):
    # V1 and V2 share R1. V1 clashes only with R2 (V3) and V2 only with R3 (V4),
    # so V1 -> R3, V2 -> R2 empties R1 without a clash.
    m_g = np.zeros((4, 4), dtype=int)
    m_g[0, 2] = m_g[2, 0] = m_g[1, 3] = m_g[3, 1] = 1
    m_g[2, 3] = m_g[3, 2] = 1
    evaluator = Evalute_Fitness(m_g, 3, 4, alpha=0.8, beta=0.2)

    # emptying R1 is one of three random choices: draw until it is the one
    rng = np.random.default_rng(seed)
    children = (merge_mutation([1, 1, 2, 3], m_g, rng) for _ in range(200))
    child = next(c for c in children if 1 not in c)

    assert evaluator._of1(child) == 0


@spill_weight_bug
def test_one_conflict_costs_more_than_any_number_of_spills():
    """Promised in config.py and docs/design.md for alpha > beta + gamma."""
    n, m, config = 100, 5, GAConfig()
    m_g = graphs.matrix(graphs.random_ranges(n, 100))
    evaluator = Evalute_Fitness(
        m_g, m, n, config.alpha, config.beta, config.gamma, normalize_conflicts=False
    )

    assert evaluator.objective(np.zeros(n, dtype=int)) < config.alpha


# Trying to break it: these hold

@pytest.mark.parametrize("allow_spill", [False, True])
def test_gpx_children_are_complete_and_in_range_for_300_variables(allow_spill):
    m_g = graphs.matrix(graphs.random_ranges(300, 100))
    rng = np.random.default_rng(0)
    low = 0 if allow_spill else 1
    p1, p2 = rng.integers(low, 16, size=(2, 300))

    for child in gpx_crossover(p1, p2, rng, m_g, allow_spill):
        assert child.shape == (300,)
        assert child.min() >= low and child.max() <= 15


def test_too_few_registers_on_a_large_graph_is_no():
    result = _solve(graphs.random_ranges(300, 100), 1, 0, generations=10)

    assert not result.success
    assert result.conflicts > 0


def test_register_count_far_above_variable_count():
    ranges = graphs.random_ranges(100, 100)

    result = _solve(ranges, 100_000, 0, generations=10)

    assert result.success
    assert 1 <= result.chromosome.min() and result.chromosome.max() <= 100_000


def test_r0_mode_with_one_register_on_a_large_graph_stays_consistent():
    result = _solve(graphs.random_ranges(300, 100), 1, 0, allow_spill=True, generations=10)

    assert set(result.chromosome.tolist()) <= {0, 1}
    assert len(result.spilled) == int(np.count_nonzero(result.chromosome == 0))

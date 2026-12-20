from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.genetic_algorithm import run_ga
from graph_coloring_evolutionary_algorithm.graph import interference_matrix
from graph_coloring_evolutionary_algorithm.io.input_file import read_problem

EXAMPLES = Path(__file__).resolve().parents[2] / "docs" / "examples"
SEEDS = (0, 1, 2)


def _graph(name):
    return interference_matrix(read_problem(EXAMPLES / name).live_ranges)


def _run(name, m, seed, allow_spill=False, **config):
    return run_ga(_graph(name), m, GAConfig(seed=seed, **config), allow_spill=allow_spill)


# (file, m, expected registers used)
YES_CASES = [
    ("input1.txt", 2, 2),
    ("input2.txt", 5, 5),
    ("input3.txt", 2, 2),
    ("input4.txt", 3, 3),
    # spare registers: the optimum is still found
    ("input1.txt", 5, 2),
    ("input4.txt", 4, 3),
]
NO_CASES = [("input2.txt", 4), ("input4.txt", 2)]


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize(("name", "m", "registers"), YES_CASES)
def test_feasible_cases_succeed_with_optimal_registers(name, m, registers, seed):
    result = _run(name, m, seed)

    assert result.success
    assert result.registers_used == registers


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize(("name", "m"), NO_CASES)
def test_infeasible_cases_do_not_succeed(name, m, seed):
    result = _run(name, m, seed, generations=60)

    assert not result.success


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize(("name", "m"), NO_CASES)
def test_spill_resolves_infeasible_cases_with_one_spill(name, m, seed):
    result = _run(name, m, seed, allow_spill=True)

    assert result.valid
    assert len(result.spilled) == 1
    assert not result.success


@pytest.mark.parametrize("seed", SEEDS)
def test_spilled_variable_for_input4_m2_is_v1_or_v4(seed):
    result = _run("input4.txt", 2, seed, allow_spill=True)

    assert result.spilled[0] in (1, 4)


@pytest.mark.parametrize("seed", SEEDS)
def test_chromosome_values_in_range(seed):
    result = _run("input2.txt", 5, seed)
    spill = _run("input2.txt", 4, seed, allow_spill=True, generations=100)

    assert result.chromosome.min() >= 1 and result.chromosome.max() <= 5
    assert spill.chromosome.min() >= 0 and spill.chromosome.max() <= 4
    assert len(result.chromosome) == len(_graph("input2.txt"))


def test_valid_result_has_no_clashing_neighbours():
    m_g = _graph("input2.txt")

    result = run_ga(m_g, 5, GAConfig(seed=0))

    for i, j in zip(*np.nonzero(np.triu(m_g, 1))):
        assert result.chromosome[i] != result.chromosome[j]


def test_history_matches_generations_run():
    result = _run("input1.txt", 2, 0)

    assert len(result.history) == result.generations_run
    assert len(result.history.mean_fitness) == result.generations_run


def test_mean_fitness_never_exceeds_best_fitness():
    result = _run("input4.txt", 3, 0)

    h = result.history
    assert all(mean <= best + 1e-12 for mean, best in zip(h.mean_fitness, h.best_fitness))


def test_elitism_makes_best_fitness_non_decreasing():
    result = _run("input2.txt", 5, 0, elitism=2)

    best = result.history.best_fitness
    assert all(b2 >= b1 - 1e-12 for b1, b2 in pairwise(best))


@pytest.mark.parametrize("name, m, spill", [("input2.txt", 5, False), ("input4.txt", 2, True)])
def test_same_seed_gives_identical_result(name, m, spill):
    a = _run(name, m, 7, allow_spill=spill)
    b = _run(name, m, 7, allow_spill=spill)

    assert np.array_equal(a.chromosome, b.chromosome)
    assert a.generations_run == b.generations_run
    assert a.history.best_fitness == b.history.best_fitness


def test_explicit_rng_is_used():
    m_g = _graph("input1.txt")

    a = run_ga(m_g, 2, rng=np.random.default_rng(5))
    b = run_ga(m_g, 2, rng=np.random.default_rng(5))

    assert np.array_equal(a.chromosome, b.chromosome)


def test_generations_run_is_capped_by_config():
    result = _run("input2.txt", 4, 0, generations=7, stall_generations=1000)

    assert result.generations_run == 7
    assert len(result.history) == 7


def test_stall_stop_ends_early_once_valid():
    result = _run("input1.txt", 5, 0, generations=300, stall_generations=5)

    assert result.success
    assert result.generations_run < 300


def test_no_stall_stop_without_valid_solution():
    # input2 with m=4 never has a valid colouring (no spill), so the run
    # must use every generation
    result = _run("input2.txt", 4, 0, generations=40, stall_generations=3)

    assert result.generations_run == 40


@pytest.mark.parametrize("selection", ["tournament", "fps"])
@pytest.mark.parametrize("crossover", ["uniform", "one_point"])
def test_operator_choices_solve_input1(selection, crossover):
    result = _run("input1.txt", 2, 0, selection=selection, crossover=crossover)

    assert result.success

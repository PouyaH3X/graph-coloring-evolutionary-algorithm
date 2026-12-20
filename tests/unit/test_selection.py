import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.operators.selection import (
    fitness_proportional_selection,
    tournament_selection,
)

SELECTORS = [fitness_proportional_selection, tournament_selection]


@pytest.mark.parametrize("select", SELECTORS)
def test_returns_k_valid_indices(select):
    rng = np.random.default_rng(0)

    chosen = select([0.2, 0.5, 0.9, 0.1], 10, rng)

    assert chosen.shape == (10,)
    assert np.all((chosen >= 0) & (chosen < 4))


@pytest.mark.parametrize("select", SELECTORS)
def test_fitter_individuals_are_chosen_more_often(select):
    rng = np.random.default_rng(1)

    counts = np.bincount(select([0.1, 0.9], 5000, rng), minlength=2)

    assert counts[1] > counts[0]


def test_fps_matches_fitness_proportions():
    rng = np.random.default_rng(2)

    counts = np.bincount(fitness_proportional_selection([1, 3], 20000, rng), minlength=2)

    assert counts[1] / counts.sum() == pytest.approx(0.75, abs=0.02)


def test_fps_never_picks_zero_fitness():
    rng = np.random.default_rng(3)

    chosen = fitness_proportional_selection([0.0, 1.0, 0.0], 1000, rng)

    assert set(chosen.tolist()) == {1}


def test_fps_all_zero_fitness_falls_back_to_uniform():
    rng = np.random.default_rng(4)

    chosen = fitness_proportional_selection([0.0, 0.0, 0.0], 300, rng)

    assert set(chosen.tolist()) == {0, 1, 2}


def test_fps_never_returns_fewer_than_k():
    """The old version could drop an individual when rounding left the last
    cumulative value just below the random number."""
    rng = np.random.default_rng(5)
    fitnesses = np.full(7, 0.1)  # 7 * (0.1 / 0.7) does not sum to exactly 1.0

    assert fitness_proportional_selection(fitnesses, 10000, rng).size == 10000


def test_tournament_of_whole_population_always_picks_best():
    rng = np.random.default_rng(6)

    chosen = tournament_selection([0.3, 0.8, 0.5], 50, rng, size=50)

    assert set(chosen.tolist()) == {1}


@pytest.mark.parametrize("select", SELECTORS)
@pytest.mark.parametrize("fitnesses", [[], [-0.1, 0.5]])
def test_invalid_fitnesses(select, fitnesses):
    with pytest.raises(ValueError):
        select(fitnesses, 2, np.random.default_rng(0))

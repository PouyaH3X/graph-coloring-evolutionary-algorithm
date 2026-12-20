import pytest

from graph_coloring_evolutionary_algorithm.config import GAConfig


def test_defaults_are_valid():
    config = GAConfig()

    assert config.population_size >= 2
    assert config.alpha > config.beta + config.gamma


def test_valid_custom_values():
    config = GAConfig(population_size=10, elitism=0, crossover="one_point", selection="fps", seed=3)

    assert config.seed == 3


@pytest.mark.parametrize(
    "kwargs",
    [
        {"population_size": 1},
        {"population_size": 0},
        {"generations": 0},
        {"stall_generations": 0},
        {"elitism": -1},
        {"population_size": 10, "elitism": 10},
        {"crossover_rate": -0.1},
        {"crossover_rate": 1.1},
        {"mutation_rate": -0.1},
        {"mutation_rate": 1.1},
        {"conflict_mutation_rate": 1.5},
        {"merge_mutation_rate": -1.0},
        {"tournament_size": 0},
        {"crossover": "two_point"},
        {"selection": "rank"},
        {"alpha": -1.0},
        {"beta": -0.01},
        {"gamma": -0.5},
    ],
)
def test_invalid_value_raises(kwargs):
    with pytest.raises(ValueError):
        GAConfig(**kwargs)


@pytest.mark.parametrize("rate", [0.0, 1.0])
def test_rate_bounds_are_inclusive(rate):
    GAConfig(crossover_rate=rate, mutation_rate=rate, conflict_mutation_rate=rate, merge_mutation_rate=rate)


def test_config_is_frozen():
    with pytest.raises(AttributeError):
        GAConfig().seed = 1

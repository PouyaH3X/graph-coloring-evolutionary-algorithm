"""Parent selection. Each function returns the indices of the selected
individuals (repeats allowed), given the population's fitness values."""

import numpy as np


def fitness_proportional_selection(
    fitnesses, k: int, rng: np.random.Generator
) -> np.ndarray:
    """Roulette wheel (FPS): individual i is picked with probability
    fitness_i / sum(fitness)."""
    fitnesses = _check(fitnesses, k)
    total = fitnesses.sum()
    if total <= 0:
        return rng.integers(0, fitnesses.size, size=k)
    cumulative = np.cumsum(fitnesses / total)
    cumulative[-1] = 1.0  # rounding must not leave a gap at the top of the wheel
    return np.searchsorted(cumulative, rng.random(k), side="right")


def tournament_selection(
    fitnesses, k: int, rng: np.random.Generator, size: int = 3
) -> np.ndarray:
    """k tournaments: each draws `size` individuals at random and keeps the fittest."""
    fitnesses = _check(fitnesses, k)
    if size < 1:
        raise ValueError(f"tournament size must be >= 1, got {size}")
    entrants = rng.integers(0, fitnesses.size, size=(k, size))
    winners = np.argmax(fitnesses[entrants], axis=1)
    return entrants[np.arange(k), winners]


SELECTIONS = {
    "fps": fitness_proportional_selection,
    "tournament": tournament_selection,
}


def _check(fitnesses, k: int) -> np.ndarray:
    fitnesses = np.asarray(fitnesses, dtype=float)
    if fitnesses.ndim != 1 or fitnesses.size == 0:
        raise ValueError("fitnesses must be a non-empty 1-D sequence")
    if np.any(fitnesses < 0):
        raise ValueError("fitness values must be non-negative")
    if k < 0:
        raise ValueError(f"k must be >= 0, got {k}")
    return fitnesses

"""Recombination of two parent colorings into two children (parents are not changed)."""

import numpy as np


def uniform_crossover(p1, p2, rng: np.random.Generator):
    """Each gene comes from either parent with probability 1/2."""
    p1, p2 = _check(p1, p2)
    mask = rng.random(p1.size) < 0.5
    return np.where(mask, p1, p2), np.where(mask, p2, p1)


def one_point_crossover(p1, p2, rng: np.random.Generator):
    """Swap the tails after a random cut point (1..n-1)."""
    p1, p2 = _check(p1, p2)
    if p1.size < 2:
        return p1.copy(), p2.copy()
    cut = int(rng.integers(1, p1.size))
    return (
        np.concatenate([p1[:cut], p2[cut:]]),
        np.concatenate([p2[:cut], p1[cut:]]),
    )


CROSSOVERS = {
    "uniform": uniform_crossover,
    "one_point": one_point_crossover,
}


def _check(p1, p2):
    p1, p2 = np.asarray(p1), np.asarray(p2)
    if p1.shape != p2.shape or p1.ndim != 1:
        raise ValueError(f"parents must be 1-D and the same length: {p1.shape} vs {p2.shape}")
    return p1, p2

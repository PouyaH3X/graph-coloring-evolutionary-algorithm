"""Mutation operators. Each returns a new chromosome; the input is not changed.
Colors are drawn from min_color..max_color (min_color=0 allows register R0)."""

import numpy as np


def random_reset_mutation(
    ch, rate: float, min_color: int, max_color: int, rng: np.random.Generator
) -> np.ndarray:
    """Each gene, with probability `rate`, gets a different random color."""
    child = np.array(ch, copy=True)
    if max_color <= min_color:
        return child
    for i in np.nonzero(rng.random(child.size) < rate)[0]:
        child[i] = _other_color(child[i], min_color, max_color, rng)
    return child


def conflict_mutation(
    ch, m_g: np.ndarray, max_color: int, rng: np.random.Generator
) -> np.ndarray:
    """Pick one vertex that shares a register with a neighbour and move it to
    the register (1..max_color) used by the fewest of its neighbours, ties
    broken at random. Unchanged if there is no conflict."""
    child = np.array(ch, copy=True)
    conflicting = conflicting_vertices(child, m_g)
    if conflicting.size == 0:
        return child
    v = rng.choice(conflicting)
    neighbour_colors = child[np.nonzero(m_g[v])[0]]
    counts = np.bincount(neighbour_colors, minlength=max_color + 1)[1 : max_color + 1]
    best = np.flatnonzero(counts == counts.min()) + 1
    child[v] = rng.choice(best)
    return child


def merge_mutation(ch, m_g: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Empty one register: pick a used register at random and move each of its
    variables to the remaining register used by the fewest of its neighbours.
    This is how the number of registers goes down; single-gene mutation rarely
    gets there. Unchanged if fewer than two registers are in use."""
    child = np.array(ch, copy=True)

    used = np.unique(child[child != 0])

    if used.size < 2:
        return child

    removed = rng.choice(used)

    vertices = np.flatnonzero(child == removed)
    others = used[used != removed]

    costs = []

    for color in others:
        conflicts = sum(np.count_nonzero(m_g[v] & (child == color)) for v in vertices)

        costs.append(conflicts)

    costs = np.asarray(costs)

    best_colors = others[costs == costs.min()]
    target = rng.choice(best_colors)

    child[vertices] = target

    return child


def conflicting_vertices(ch, m_g: np.ndarray) -> np.ndarray:
    """Vertices (not in R0) with at least one neighbour of the same color."""
    ch = np.asarray(ch)
    same = (ch[:, None] == ch[None, :]) & (np.asarray(m_g) == 1)
    return np.flatnonzero(same.any(axis=1) & (ch != 0))


def _other_color(current: int, min_color: int, max_color: int, rng) -> int:
    color = int(rng.integers(min_color, max_color))  # one fewer choice ...
    return color + 1 if color >= current else color  # ... skipping `current`

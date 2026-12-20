"""Interference graph: one vertex per variable, an edge where live ranges overlap."""

import numpy as np


def ranges_overlap(a: tuple[int, int], b: tuple[int, int]) -> bool:
    """Live ranges F..E overlap unless one ends where (or before) the other
    starts: per the project definition, a shared endpoint is not an overlap."""
    return a[0] < b[1] and b[0] < a[1]


def interference_matrix(live_ranges: list[tuple[int, int]]) -> np.ndarray:
    """Symmetric 0/1 adjacency matrix; vertex i is variable V(i+1)."""
    n = len(live_ranges)
    m_g = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(i + 1, n):
            if ranges_overlap(live_ranges[i], live_ranges[j]):
                m_g[i, j] = m_g[j, i] = 1
    return m_g

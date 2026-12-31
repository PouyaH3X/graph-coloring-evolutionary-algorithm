"""Seeded large problems whose exact answers are known, for benchmarks and stress tests.

Live ranges form interval graphs, so two exact values are cheap to compute:
the fewest registers (most ranges live at once) and the fewest spills for a given m.
"""

import numpy as np

from graph_coloring_evolutionary_algorithm.graph import interference_matrix

Ranges = list[tuple[int, int]]


def random_ranges(n: int, seed: int, dense: bool = False) -> Ranges:
    """Sparse: program length grows with n, so the minimum register count stays near 10-17.
    Dense: always 100 lines, so the minimum register count grows with n."""
    rng = np.random.default_rng(seed)
    lines, longest = (100, 25) if dense else (n, 12)
    starts = rng.integers(1, lines - 1, size=n)
    lengths = rng.integers(1, longest + 1, size=n)
    return [(int(s), int(min(lines, s + d))) for s, d in zip(starts, lengths)]


def star_ranges(n: int) -> Ranges:
    """Shape of docs/examples/input5.txt: V1 overlaps all others, which are disjoint. Needs 2."""
    return [(1, n + 1)] + [(i, i + 1) for i in range(1, n)]


def min_registers(ranges: Ranges) -> int:
    points = {f for f, _ in ranges}
    return max(sum(f <= p < e for f, e in ranges) for p in points)


def min_spills(ranges: Ranges, m: int) -> int:
    """Sweep by start; when more than m ranges are live, drop the one that ends last."""
    live, spilled = [], 0
    for f, e in sorted(ranges):
        live = [x for x in live if x > f] + [e]
        if len(live) > m:
            live.remove(max(live))
            spilled += 1
    return spilled


def optimal_coloring(ranges: Ranges) -> np.ndarray:
    """Valid coloring with exactly min_registers colors (greedy in order of start)."""
    colors = np.zeros(len(ranges), dtype=int)
    free_at: list[int] = []  # free_at[c] = line where register c + 1 becomes free
    for i in sorted(range(len(ranges)), key=lambda i: ranges[i]):
        f, e = ranges[i]
        c = next((c for c, end in enumerate(free_at) if end <= f), len(free_at))
        if c == len(free_at):
            free_at.append(e)
        free_at[c] = e
        colors[i] = c + 1
    return colors


def complete_matrix(n: int) -> np.ndarray:
    return np.ones((n, n), dtype=int) - np.eye(n, dtype=int)


def matrix(ranges: Ranges) -> np.ndarray:
    return interference_matrix(ranges)

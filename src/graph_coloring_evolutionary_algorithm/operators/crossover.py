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


def gpx_crossover(
    p1,
    p2,
    rng: np.random.Generator,
    m_g: np.ndarray,
    allow_spill: bool = False,
):
    """
    Greedy Partition Crossover (GPX) for graph coloring.

    Selects the largest remaining color class alternately
    from both parents and builds two new offspring.

    Remaining unassigned vertices are placed into the
    child color with the fewest conflicts.
    """

    p1, p2 = _check(p1, p2)

    graph = np.asarray(m_g, dtype=bool)
    n = p1.size

    if graph.shape != (n, n):
        raise ValueError(f"m_g must have shape {(n, n)}, got {graph.shape}")

    child1 = _gpx_make_child(p1, p2, graph, rng, allow_spill)

    child2 = _gpx_make_child(p2, p1, graph, rng, allow_spill)

    return child1, child2


def _gpx_make_child(first, second, graph, rng, allow_spill):

    n = first.size

    # -1 means unassigned.
    child = np.full(n, -1, dtype=int)

    # Keep vertices spilled by both parents.
    if allow_spill:
        common_spilled = (first == 0) & (second == 0)
        child[common_spilled] = 0

    # Build color partitions for both parents.
    first_classes = {
        int(color): set(np.flatnonzero(first == color).tolist())
        for color in np.unique(first)
        if color > 0
    }

    second_classes = {
        int(color): set(np.flatnonzero(second == color).tolist())
        for color in np.unique(second)
        if color > 0
    }

    # Maximum number of colors used by either parent.
    max_child_colors = max(len(first_classes), len(second_classes))

    next_child_color = 1

    # Main GPX loop.
    for round_index in range(max_child_colors):
        if round_index % 2 == 0:
            preferred = first_classes
            fallback = second_classes
        else:
            preferred = second_classes
            fallback = first_classes

        # Select the largest available color class.
        selected = _take_largest_class(preferred, rng)

        if not selected:
            selected = _take_largest_class(fallback, rng)

        if not selected:
            break

        vertices = np.fromiter(selected, dtype=int)

        # Assign selected partition to a new child color.
        child[vertices] = next_child_color
        next_child_color += 1

        # Remove selected vertices from both parents.
        for partitions in (first_classes, second_classes):
            for color_class in partitions.values():
                color_class.difference_update(selected)

    # Complete unassigned vertices.
    remaining = np.flatnonzero(child == -1)

    if remaining.size:
        degrees = graph.sum(axis=1)
        tie_break = rng.random(n)

        # Process high-degree vertices first.
        order = sorted(
            remaining.tolist(),
            key=lambda v: (-int(degrees[v]), tie_break[v]),
        )

        available_colors = list(range(1, next_child_color))

        if not available_colors and not allow_spill:
            available_colors = [1]

        for vertex in order:
            if not available_colors:
                child[vertex] = 0
                continue

            # Count neighboring vertices in each child color.
            conflicts = np.array(
                [
                    np.count_nonzero(graph[vertex] & (child == color))
                    for color in available_colors
                ]
            )

            best = np.flatnonzero(conflicts == conflicts.min())

            if conflicts.min() == 0:
                chosen = int(rng.choice(np.asarray(available_colors)[best]))

                child[vertex] = chosen

            elif allow_spill:
                # Prefer spill over introducing a conflict.
                child[vertex] = 0

            else:
                chosen = int(rng.choice(np.asarray(available_colors)[best]))

                child[vertex] = chosen

    if np.any(child == -1):
        raise RuntimeError("GPX crossover left unassigned vertices")

    return child


def _take_largest_class(partitions, rng):
    """Select the largest non-empty color class."""

    non_empty = [vertices for vertices in partitions.values() if vertices]

    if not non_empty:
        return set()

    largest_size = max(len(vertices) for vertices in non_empty)

    tied = [vertices for vertices in non_empty if len(vertices) == largest_size]

    chosen_index = int(rng.integers(len(tied)))

    return set(tied[chosen_index])


CROSSOVERS = {
    "uniform": uniform_crossover,
    "one_point": one_point_crossover,
    "gpx": gpx_crossover,
}


def _check(p1, p2):
    p1, p2 = np.asarray(p1), np.asarray(p2)
    if p1.shape != p2.shape or p1.ndim != 1:
        raise ValueError(
            f"parents must be 1-D and the same length: {p1.shape} vs {p2.shape}"
        )
    return p1, p2

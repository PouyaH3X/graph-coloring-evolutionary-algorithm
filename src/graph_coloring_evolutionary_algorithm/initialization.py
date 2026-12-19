import numbers

import numpy as np


def _check_positive_int(name: str, value) -> None:
    if isinstance(value, bool) or not isinstance(value, numbers.Integral):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    if value < 1:
        raise ValueError(f"{name} must be >= 1, got {value}")


def init_population(
    n_ch: int,
    n_vertices: int,
    n_colors: int,
    rng: np.random.Generator | None = None,
    min_color: int = 1,
) -> list[np.ndarray]:
    """Random population: each chromosome gives every vertex a color in
    min_color..n_colors (min_color=0 allows register R0, i.e. spilling)."""
    _check_positive_int("n_ch", n_ch)
    _check_positive_int("n_vertices", n_vertices)
    _check_positive_int("n_colors", n_colors)
    rng = rng if rng is not None else np.random.default_rng()
    return [
        rng.integers(min_color, n_colors + 1, size=n_vertices)
        for _ in range(n_ch)
    ]

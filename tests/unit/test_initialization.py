
import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.initialization import (
    init_population,
)


# Valid Test Cases

VALID_CASES = [
    (10, 5, 4),
    (15, 10, 9),
    (20, 3, 2),
    (5, 8, 1),
]


# Population Structure Tests

@pytest.mark.parametrize(
    "n_ch, n_vertices, n_colors",
    VALID_CASES,
)
def test_population_size(n_ch, n_vertices, n_colors):
    population = init_population(n_ch, n_vertices, n_colors)

    assert len(population) == n_ch


@pytest.mark.parametrize(
    "n_ch, n_vertices, n_colors",
    VALID_CASES,
)
def test_vertices_size(n_ch, n_vertices, n_colors):
    population = init_population(n_ch, n_vertices, n_colors)

    assert all(
        chromosome.shape == (n_vertices,)
        for chromosome in population
    )


def test_population_output_type():
    population = init_population(10, 5, 4)

    assert isinstance(population, list)

    assert all(
        isinstance(chromosome, np.ndarray)
        for chromosome in population
    )


# Color Validation Tests

@pytest.mark.parametrize(
    "n_ch, n_vertices, n_colors",
    VALID_CASES,
)
def test_population_colors_are_integers(
    n_ch, n_vertices, n_colors
):
    population = init_population(n_ch, n_vertices, n_colors)

    assert all(
        np.issubdtype(chromosome.dtype, np.integer)
        for chromosome in population
    )


@pytest.mark.parametrize(
    "n_ch, n_vertices, n_colors",
    VALID_CASES,
)
def test_population_colors_range(
    n_ch, n_vertices, n_colors
):
    population = init_population(n_ch, n_vertices, n_colors)

    assert all(
        np.all(
            (chromosome >= 1) & (chromosome <= n_colors)
        )
        for chromosome in population
    )


# Invalid Population Size Tests

@pytest.mark.parametrize(
    "n_ch, expected_error",
    [
        (0, ValueError),
        (-10, ValueError),
        (20.2, TypeError),
        ("10", TypeError),
        (None, TypeError),
        (True, TypeError),
    ],
)
def test_invalid_population_size(n_ch, expected_error):
    with pytest.raises(expected_error):
        init_population(n_ch, 5, 4)


# Invalid Vertex Count Tests

@pytest.mark.parametrize(
    "n_vertices, expected_error",
    [
        (0, ValueError),
        (-10, ValueError),
        (20.2, TypeError),
        ("5", TypeError),
        (None, TypeError),
        (True, TypeError),
    ],
)
def test_invalid_vertex_count(n_vertices, expected_error):
    with pytest.raises(expected_error):
        init_population(10, n_vertices, 4)


# Invalid Color Count Tests


@pytest.mark.parametrize(
    "n_colors, expected_error",
    [
        (0, ValueError),
        (-1, ValueError),
        (-5, ValueError),
        (2.5, TypeError),
        (3.0, TypeError),
        ("4", TypeError),
        (None, TypeError),
        (True, TypeError),
    ],
)
def test_invalid_color_count(n_colors, expected_error):
    with pytest.raises(expected_error):
        init_population(10, 5, n_colors)

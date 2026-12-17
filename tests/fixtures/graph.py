import numpy as np
import pytest


@pytest.fixture
def triangle_matrix():
    """Complete graph K3."""
    return np.array([
        [0, 1, 1],
        [1, 0, 1],
        [1, 1, 0]
    ])


@pytest.fixture
def single_vertex_matrix():
    """Graph with one vertex."""
    return np.array([
        [0]
    ])


@pytest.fixture
def empty_graph_matrix():
    """Graph with four isolated vertices."""
    return np.zeros((4, 4), dtype=int)


@pytest.fixture
def disconnected_matrix():
    """Graph with two disconnected components."""
    return np.array([
        [0, 1, 0, 0],
        [1, 0, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 0]
    ])


@pytest.fixture
def two_vertex_matrix():
    """Graph with two connected vertices."""
    return np.array([
        [0, 1],
        [1, 0]
    ])

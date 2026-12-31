import pytest

from graph_coloring_evolutionary_algorithm.fitness import Evalute_Fitness


@pytest.fixture
def fitness_evaluator(triangle_matrix):
    return Evalute_Fitness(
        m_g=triangle_matrix,
        max_colors=3,
        nodes=3,
        alpha=0.8,
        beta=0.2
    )


@pytest.fixture
def single_vertex_evaluator(single_vertex_matrix):
    return Evalute_Fitness(
        m_g=single_vertex_matrix,
        max_colors=1,
        nodes=1,
        alpha=0.8,
        beta=0.2
    )


@pytest.fixture
def empty_graph_evaluator(empty_graph_matrix):
    return Evalute_Fitness(
        m_g=empty_graph_matrix,
        max_colors=4,
        nodes=4,
        alpha=0.8,
        beta=0.2
    )


@pytest.fixture
def disconnected_graph_evaluator(disconnected_matrix):
    return Evalute_Fitness(
        m_g=disconnected_matrix,
        max_colors=4,
        nodes=4,
        alpha=0.8,
        beta=0.2
    )


@pytest.fixture
def two_vertex_evaluator(two_vertex_matrix):
    return Evalute_Fitness(
        m_g=two_vertex_matrix,
        max_colors=2,
        nodes=2,
        alpha=0.8,
        beta=0.2
    )

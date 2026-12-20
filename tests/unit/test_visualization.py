import numpy as np
import pytest

from graph_coloring_evolutionary_algorithm.graph import interference_matrix
from graph_coloring_evolutionary_algorithm.metrics import History
from graph_coloring_evolutionary_algorithm.visualization import (
    plot_convergence,
    plot_interference_graph,
    plot_live_ranges,
)

RANGES = [(1, 4), (3, 6), (5, 8), (2, 7)]
LINES = 8
PNG_MAGIC = b"\x89PNG"


def _assert_png(path):
    assert path.exists() and path.stat().st_size > 0
    assert path.read_bytes()[:4] == PNG_MAGIC


def _history(generations=5):
    h = History()
    for g in range(generations):
        h.record(np.array([0.1 * g, 0.2 * g + 0.1]), np.array([5.0 - g, 3.0 - g / 2]))
    return h


@pytest.mark.parametrize("chromosome", [None, np.array([1, 2, 1, 3]), np.array([1, 0, 2, 0])])
def test_live_ranges_writes_png(tmp_path, chromosome):
    out = tmp_path / "ranges.png"
    plot_live_ranges(RANGES, LINES, chromosome, out)
    _assert_png(out)


@pytest.mark.parametrize(
    "chromosome",
    [None, np.array([1, 2, 1, 3]), np.array([1, 0, 2, 0]), np.array([1, 1, 2, 1])],  # last: conflicts
)
def test_interference_graph_writes_png(tmp_path, chromosome):
    out = tmp_path / "graph.png"
    plot_interference_graph(interference_matrix(RANGES), chromosome, out)
    _assert_png(out)


def test_single_variable(tmp_path):
    plot_live_ranges([(1, 3)], 3, np.array([1]), tmp_path / "r.png")
    plot_interference_graph(interference_matrix([(1, 3)]), np.array([1]), tmp_path / "g.png")
    _assert_png(tmp_path / "r.png")
    _assert_png(tmp_path / "g.png")


def test_convergence_writes_png(tmp_path):
    out = tmp_path / "conv.png"
    plot_convergence(_history(), out, title="input1, m=2")
    _assert_png(out)


def test_convergence_single_generation(tmp_path):
    plot_convergence(_history(1), tmp_path / "conv.png")
    _assert_png(tmp_path / "conv.png")


def test_convergence_empty_history_raises(tmp_path):
    with pytest.raises(ValueError):
        plot_convergence(History(), tmp_path / "conv.png")


def test_nested_directory_is_created(tmp_path):
    out = tmp_path / "a" / "b" / "conv.png"
    plot_convergence(_history(), out)
    _assert_png(out)


def test_chromosome_length_mismatch_raises(tmp_path):
    with pytest.raises(ValueError):
        plot_live_ranges(RANGES, LINES, np.array([1, 2]), tmp_path / "r.png")
    with pytest.raises(ValueError):
        plot_interference_graph(interference_matrix(RANGES), np.array([1, 2]), tmp_path / "g.png")

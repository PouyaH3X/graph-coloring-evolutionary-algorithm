import numpy as np
from rich.console import Console

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.genetic_algorithm import run_ga
from graph_coloring_evolutionary_algorithm.io.input_file import parse_problem
from graph_coloring_evolutionary_algorithm.io.pretty import (
    _bar,
    render_problem,
    render_result,
)
from graph_coloring_evolutionary_algorithm.metrics import History
from graph_coloring_evolutionary_algorithm.results import AllocationResult

PROBLEM = parse_problem("L: 8\nn: 4\nV1: 2..7\nV2: 1..4\nV3: 5..8\nV4: 3..6\nm: 3, 2\n")


def _text(renderable) -> str:
    console = Console(width=120, record=True, color_system=None)
    console.print(renderable)
    return console.export_text()


def _result(chromosome, m, conflicts=0, allow_spill=False):
    history = History()
    history.record(np.array([0.5, 0.9]), np.array([1.0, 0.1]))
    return AllocationResult(m, allow_spill, np.array(chromosome), conflicts, history, 1)


def test_yes_result_shows_badge_and_allocation():
    out = _text(render_result(_result([3, 2, 2, 1], 3), PROBLEM))

    assert "YES" in out and "m = 3" in out
    assert "3 of 3 used" in out
    assert "V1" in out and "2..7" in out and "R3" in out


def test_no_result_has_no_table():
    out = _text(render_result(_result([1, 1, 2, 2], 2, conflicts=1), PROBLEM))

    assert "NO" in out and "1 clashing pair" in out
    assert "Register" not in out


def test_spill_result_lists_spilled_variables():
    out = _text(render_result(_result([2, 1, 1, 0], 2, allow_spill=True), PROBLEM))

    assert "SPILL" in out and "R0 spilled" in out
    assert "Spilled: V4" in out


def test_problem_panel_shows_registers_actually_run():
    m_g = np.zeros((4, 4), dtype=int)

    out = _text(render_problem(PROBLEM, m_g, GAConfig(seed=7), [5]))

    assert "Registers (m)" in out and "5" in out and "seed 7" in out


def test_bar_covers_live_range_one_column_per_line_step():
    # L=8 -> 7 columns, column j covers lines [j+1, j+2]
    assert _bar(2, 7, 8, 7, "", False).plain == "·█████·"
    assert _bar(1, 4, 8, 7, "", True).plain == "░░░····"


def test_bar_is_scaled_for_long_programs():
    bar = _bar(1, 1000, 1000, 60, "", False).plain

    assert len(bar) == 60 and set(bar) == {"█"}


def test_on_generation_called_once_per_generation():
    m_g = np.array([[0, 1], [1, 0]])
    seen = []

    result = run_ga(m_g, 2, GAConfig(seed=0, generations=5, stall_generations=100),
                    on_generation=lambda g, h: seen.append((g, len(h))))

    assert seen == [(g, g) for g in range(1, result.generations_run + 1)]

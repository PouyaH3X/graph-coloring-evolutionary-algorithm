import numpy as np

from graph_coloring_evolutionary_algorithm.io.input_file import Problem
from graph_coloring_evolutionary_algorithm.io.solution import format_result, to_dict
from graph_coloring_evolutionary_algorithm.metrics import History
from graph_coloring_evolutionary_algorithm.results import AllocationResult

PROBLEM = Problem(lines=8, live_ranges=[(2, 7), (1, 4), (5, 8), (3, 6)], registers=[2])


def make(chromosome, m=2, conflicts=0, allow_spill=False):
    return AllocationResult(m, allow_spill, np.array(chromosome), conflicts, History(), 5)


def test_yes_lists_registers_and_count():
    text = format_result(make([1, 2, 2, 1]), PROBLEM)

    assert text.splitlines()[0] == "m = 2: YES"
    assert "V1 -> R1" in text and "V2 -> R2" in text
    assert "Registers used: 2" in text


def test_no_says_none_found_not_proof():
    text = format_result(make([1, 1, 1, 1], conflicts=3), PROBLEM)

    assert text.startswith("m = 2: NO")
    assert "no valid allocation found" in text
    assert "no proof" in text
    assert "V1 ->" not in text


def test_spill_run_marks_r0_and_lists_spilled():
    text = format_result(make([1, 2, 2, 0], allow_spill=True), PROBLEM)

    assert "V4 -> R0 (spilled)" in text
    assert "Registers used: 2" in text
    assert "Spilled variables: V4" in text


def test_spill_run_without_spills_is_yes():
    text = format_result(make([1, 2, 2, 1], allow_spill=True), PROBLEM)

    assert ": YES" in text
    assert "Spilled" not in text


def test_to_dict_is_json_serialisable():
    import json

    d = to_dict(make([1, 2, 2, 0], allow_spill=True), PROBLEM)
    json.dumps(d)

    assert d["answer"] == "NO"
    assert d["valid"] is True
    assert d["allocation"]["V4"] == "R0"
    assert d["spilled"] == ["V4"]
    assert d["registers_used"] == 2


def test_to_dict_yes():
    d = to_dict(make([1, 2, 2, 1]), PROBLEM)

    assert d["answer"] == "YES"
    assert d["m"] == 2

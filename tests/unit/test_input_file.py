from pathlib import Path

import pytest

from graph_coloring_evolutionary_algorithm.io.input_file import (
    parse_problem,
    read_problem,
)

EXAMPLES = Path(__file__).resolve().parents[2] / "docs" / "examples"


def test_read_sample_input_1():
    problem = read_problem(EXAMPLES / "input1.txt")

    assert problem.lines == 20
    assert problem.n_variables == 9
    assert problem.live_ranges[0] == (1, 4)
    assert problem.live_ranges[-1] == (17, 20)
    assert problem.registers == [2]


@pytest.mark.parametrize(
    "name, registers",
    [("input2.txt", [5, 4]), ("input4.txt", [3, 2])],
)
def test_several_register_counts(name, registers):
    assert read_problem(EXAMPLES / name).registers == registers


def test_m_as_plain_list():
    problem = parse_problem("L: 4\nn: 1\nV1: 1..2\nm: 3, 1\n")

    assert problem.registers == [3, 1]


def test_blank_lines_and_comments_are_ignored():
    problem = parse_problem("# sample\n\nL: 4\nn: 1\n\nV1: 1..2\nm: 1\n")

    assert problem.live_ranges == [(1, 2)]


def test_variables_may_be_listed_out_of_order():
    problem = parse_problem("L: 6\nn: 2\nV2: 3..6\nV1: 1..4\nm: 2\n")

    assert problem.live_ranges == [(1, 4), (3, 6)]


@pytest.mark.parametrize(
    "text",
    [
        "n: 1\nV1: 1..2\nm: 1\n",                 # no L
        "L: 4\nV1: 1..2\nm: 1\n",                 # no n
        "L: 4\nn: 1\nV1: 1..2\n",                 # no m
        "L: 4\nn: 2\nV1: 1..2\nm: 1\n",           # V2 missing
        "L: 4\nn: 1\nV1: 1..2\nV1: 1..3\nm: 1\n", # V1 twice
        "L: 4\nn: 1\nV1: 2..2\nm: 1\n",           # F == E
        "L: 4\nn: 1\nV1: 3..2\nm: 1\n",           # F > E
        "L: 4\nn: 1\nV1: 0..2\nm: 1\n",           # F < 1
        "L: 4\nn: 1\nV1: 1..5\nm: 1\n",           # E > L
        "L: 4\nn: 1\nV1: 1-2\nm: 1\n",            # bad range syntax
        "L: 4\nn: 1\nV1: 1..2\nm: 0\n",           # m < 1
        "L: four\nn: 1\nV1: 1..2\nm: 1\n",        # not an int
        "L: 4\nn: 1\nV1: 1..2\nm: 1\nX: 3\n",     # unknown key
    ],
)
def test_invalid_input_is_rejected(text):
    with pytest.raises(ValueError):
        parse_problem(text)

import io
from pathlib import Path

import pytest
from rich.console import Console

from graph_coloring_evolutionary_algorithm.cli import main
from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.interactive import run_interactive

EXAMPLES = Path(__file__).resolve().parents[2] / "docs" / "examples"


def _run(answers: list[str], config: GAConfig | None = None) -> tuple[int, str]:
    config = config if config is not None else GAConfig(seed=1)
    out = io.StringIO()
    console = Console(file=out, width=110, color_system=None)
    code = run_interactive(config, console=console, stream=io.StringIO("\n".join(answers) + "\n"))
    return code, out.getvalue()


def test_typed_in_problem_with_spill():
    # sample input 4, typed in; m = 3 then 2; allow R0; default GA settings; no plots
    code, out = _run(["type", "8", "4", "2..7", "1..4", "5..8", "3..6", "3, 2", "y", "n", "", "n"])

    assert code == 0
    assert "YES" in out and "m = 3" in out
    assert "SPILL" in out and "Spilled: V" in out


def test_invalid_answers_are_asked_again():
    code, out = _run([
        "type",
        "abc", "1", "8",           # L: not a number, too small, ok
        "0", "1",                  # n: too small, ok
        "2-7", "9..10", "3..1", "2..7",  # V1: bad syntax, E > L, F > E, ok
        "x", "0", "2",             # m: not a number, < 1, ok
        "n", "n", "", "n",
    ])

    assert code == 0
    assert "'abc' is not a whole number" in out
    assert "must be at least 2" in out and "must be at least 1" in out
    assert "write it as F..E" in out and "need 1 <= F < E <= 8" in out
    assert "give one or more whole numbers" in out
    assert "YES" in out


def test_file_mode_uses_the_file_and_its_m_values():
    code, out = _run(["does-not-exist.txt", str(EXAMPLES / "input2.txt"), "", "n", "n", "", "n"])

    assert code == 0
    assert "No such file" in out
    assert "m = 5" in out and "m = 4" in out


def test_changed_ga_settings_are_used():
    settings = ["30", "20", "10", "one_point", "0.8", "0.1", "0.5", "0.1",
                "fps", "2", "1", "0.8", "0.2", "0.3", "5"]
    code, out = _run([str(EXAMPLES / "input1.txt"), "", "n", "y", *settings, "", "n"])

    assert code == 0
    assert "population 30, up to 20 generations, fps selection, one_point crossover, seed 5" in out


def test_invalid_ga_settings_are_asked_again():
    bad = ["60", "300", "80", "uniform", "0.9", "0.05", "0.5", "0.1",
           "tournament", "3", "60", "0.8", "0.2", "0.3", "1"]   # elitism 60 >= population
    good = [*bad[:10], "2", *bad[11:]]
    code, out = _run([str(EXAMPLES / "input3.txt"), "", "n", "y", *bad, *good, "", "n"])

    assert code == 0
    assert "elitism" in out and "please enter the settings again" in out
    assert "YES" in out


def test_plots_are_saved(tmp_path):
    code, _ = _run([str(EXAMPLES / "input4.txt"), "3", "n", "n", "y", str(tmp_path), "n"])

    assert code == 0
    assert {p.name for p in tmp_path.iterdir()} == {
        "live_ranges_m3.png", "graph_m3.png", "convergence_m3.png"
    }


def test_solve_another_problem_loops():
    one = [str(EXAMPLES / "input3.txt"), "", "n", "n", ""]
    code, out = _run([*one, "y", *one, "n"])

    assert code == 0
    assert out.count("Register allocation by graph coloring") == 1
    assert out.count("YES") == 2


def test_no_file_without_terminal_is_an_error(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(""))

    assert main([]) == 2
    assert "no input file given" in capsys.readouterr().err


@pytest.mark.parametrize("exc", [KeyboardInterrupt, EOFError])
def test_ctrl_c_or_ctrl_d_quits_cleanly(monkeypatch, exc):
    def boom(*args, **kwargs):
        raise exc

    monkeypatch.setattr("rich.prompt.Prompt.ask", boom)

    code, out = _run([])

    assert code == 0 and "Bye." in out


def test_running_out_of_answers_quits_instead_of_looping():
    code, out = _run(["type", "8"])  # input ends while asking for n

    assert code == 0 and "Bye." in out


def test_typing_file_asks_for_the_path_instead():
    code, out = _run(["file", str(EXAMPLES / "input3.txt"), "", "n", "n", "", "n"])

    assert code == 0
    assert "enter the path of the file" in out and "YES" in out


def test_empty_answer_loads_the_first_sample(monkeypatch):
    monkeypatch.chdir(EXAMPLES.parents[1])  # repo root

    code, out = _run(["", "", "n", "n", "", "n"])

    assert code == 0
    assert "Code lines (L)     20" in out  # docs/examples/input1.txt


def test_answering_no_to_plots_saves_nothing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    code, _ = _run([str(EXAMPLES / "input3.txt"), "", "n", "n", "n", "n"])

    assert code == 0
    assert list(tmp_path.iterdir()) == []

import json
from pathlib import Path

from graph_coloring_evolutionary_algorithm.cli import main

EXAMPLES = Path(__file__).resolve().parents[2] / "docs" / "examples"


def run(capsys, name, *args):
    code = main([str(EXAMPLES / name), "--seed", "1", *args])
    return code, capsys.readouterr()


def results(capsys, name, *args):
    code, out = run(capsys, name, "--json", *args)
    assert code == 0
    return json.loads(out.out)


def test_input1_yes(capsys):
    code, out = run(capsys, "input1.txt")

    assert code == 0
    assert "m = 2: YES" in out.out
    assert "Registers used: 2" in out.out


def test_input2_yes_and_no(capsys):
    r = results(capsys, "input2.txt")

    assert [(x["m"], x["answer"]) for x in r] == [(5, "YES"), (4, "NO")]


def test_input3_yes(capsys):
    r = results(capsys, "input3.txt")

    assert [(x["m"], x["answer"]) for x in r] == [(2, "YES")]


def test_input4_yes_and_no(capsys):
    r = results(capsys, "input4.txt")

    assert [(x["m"], x["answer"]) for x in r] == [(3, "YES"), (2, "NO")]


def test_spill_input4_spills_one(capsys):
    r = results(capsys, "input4.txt", "--spill")

    assert [(x["m"], x["allow_spill"], x["answer"]) for x in r] == [
        (3, False, "YES"), (2, False, "NO"), (2, True, "NO"),
    ]
    assert len(r[2]["spilled"]) == 1 and r[2]["valid"]


def test_spill_input2_spills_one(capsys):
    r = results(capsys, "input2.txt", "--spill")

    spill = [x for x in r if x["allow_spill"]]
    assert len(spill) == 1 and spill[0]["m"] == 4
    assert len(spill[0]["spilled"]) == 1


def test_text_spill_output(capsys):
    code, out = run(capsys, "input4.txt", "--spill")

    assert code == 0
    assert "(spilled)" in out.out and "Spilled variables:" in out.out


def test_m_override_comma_and_repeat(capsys):
    r = results(capsys, "input1.txt", "--m", "3,4", "--m", "5")

    assert [x["m"] for x in r] == [3, 4, 5]
    assert all(x["answer"] == "YES" for x in r)


def test_option_values_reach_config(capsys):
    r = results(capsys, "input1.txt", "--generations", "1", "--stall-generations", "1",
                "--population-size", "4", "--elitism", "1")

    assert r[0]["generations_run"] == 1


def test_missing_file_exit_2(capsys):
    code = main(["no-such-file.txt"])

    assert code == 2
    err = capsys.readouterr().err
    assert err.startswith("error:") and "Traceback" not in err


def test_malformed_input_exit_2(capsys, tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_text("L: 5\nn: 1\nV1: 4..2\nm: 2\n")

    assert main([str(bad)]) == 2
    assert "V1" in capsys.readouterr().err


def test_bad_config_value_exit_2(capsys):
    code = main([str(EXAMPLES / "input1.txt"), "--population-size", "1"])

    assert code == 2
    assert "population_size" in capsys.readouterr().err


def test_bad_choice_and_bad_m_exit_2(capsys):
    assert main([str(EXAMPLES / "input1.txt"), "--crossover", "nope"]) == 2
    assert main([str(EXAMPLES / "input1.txt"), "--m", "x"]) == 2
    assert main([str(EXAMPLES / "input1.txt"), "--population-size", "abc"]) == 2

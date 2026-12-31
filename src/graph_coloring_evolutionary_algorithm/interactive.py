"""Interactive mode: `graph-coloring` without an input file asks for the
problem (from a file or typed in), the options and the GA settings, then
shows the colored results. Every answer is checked and asked again if invalid."""

import dataclasses
import re
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from rich.console import Console
from rich.prompt import Confirm, Prompt
from rich.rule import Rule

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.io.input_file import Problem, read_problem

_RANGE = re.compile(r"^\s*(\d+)\s*\.\.\s*(\d+)\s*$")
_CHOICES = {
    "crossover": ["uniform", "one_point", "gpx"],
    "selection": ["tournament", "fps"],
}
_EXAMPLES = Path("docs/examples")


def run_interactive(
    config: GAConfig, console: Console | None = None, stream: TextIO | None = None
) -> int:
    """Ask, solve, show; repeat while the user wants to. `stream` replaces
    stdin (for tests)."""
    from graph_coloring_evolutionary_algorithm.cli import solve_and_report

    console = console if console is not None else Console()
    ask = _Asker(console, stream)
    console.print(Rule("[bold cyan]Register allocation by graph coloring (GA)[/]"))
    console.print("[dim]Press Ctrl+C at any time to quit.[/]\n")
    try:
        while True:
            problem = _ask_problem(ask, console)
            registers = ask.int_list(
                "Registers m (comma-separate to try several)",
                default=", ".join(map(str, problem.registers))
                if problem.registers
                else None,
            )
            spill = ask.confirm(
                "If a value of m fails, retry with register R0 (spill)?", True
            )
            if ask.confirm("Change the GA settings?", False):
                config = _ask_config(ask, config)
            plot_dir = None
            if ask.confirm("Save plots (live ranges, graph, convergence)?", False):
                plot_dir = ask.text("  Folder", "outputs")

            console.print()
            solve_and_report(
                problem,
                registers,
                config,
                spill=spill,
                plot_dir=plot_dir,
                pretty=True,
                console=console,
            )
            if not ask.confirm("\nSolve another problem?", False):
                return 0
            console.print(Rule())
    except KeyboardInterrupt, EOFError:
        console.print("\n[dim]Bye.[/]")
        return 0


def _ask_problem(ask: _Asker, console: Console) -> Problem:
    samples = sorted(_EXAMPLES.glob("*.txt")) if _EXAMPLES.is_dir() else []
    if samples:
        console.print("[dim]Samples: " + ", ".join(str(p) for p in samples) + "[/]")

    def load(answer: str) -> Problem | None:
        answer = answer.strip()
        if answer.lower() in ("type", "t"):
            return None  # typed in below
        if answer.lower() == "file":  # older wording of this prompt
            raise ValueError(
                "enter the path of the file, e.g. docs/examples/input1.txt"
            )
        return read_problem(answer)

    problem = ask.until_valid(
        "Input file (or [bold]type[/] to enter the problem by hand)",
        load,
        str(samples[0]) if samples else None,
    )
    if problem is not None:
        return problem

    lines = ask.int("Number of code lines L", minimum=2)
    n = ask.int("Number of variables n", minimum=1)
    console.print(
        f"[dim]Live range of each variable as F..E, with 1 <= F < E <= {lines}[/]"
    )
    ranges = [
        ask.until_valid(f"  V{i}", lambda text: _parse_range(text, lines))
        for i in range(1, n + 1)
    ]
    return Problem(lines, ranges, [])  # m is asked next


def _parse_range(text: str, lines: int) -> tuple[int, int]:
    match = _RANGE.match(text)
    if not match:
        raise ValueError("write it as F..E, for example 2..7")
    f, e = int(match.group(1)), int(match.group(2))
    if not 1 <= f < e <= lines:
        raise ValueError(f"need 1 <= F < E <= {lines}")
    return f, e


def _ask_config(ask: _Asker, config: GAConfig) -> GAConfig:
    while True:
        values = {}
        for field in dataclasses.fields(GAConfig):
            current = getattr(config, field.name)
            label = "  " + field.name.replace("_", " ")
            if field.name in _CHOICES:
                values[field.name] = ask.choice(label, _CHOICES[field.name], current)
            elif field.name == "seed":
                seed = ask.text(
                    label + " (empty = random)", "" if current is None else str(current)
                )
                values[field.name] = (
                    int(seed) if seed.strip().lstrip("-").isdigit() else None
                )
            else:
                values[field.name] = ask.until_valid(
                    label, _number(type(current)), str(current)
                )
        try:
            return GAConfig(**values)
        except ValueError as e:
            ask.console.print(f"[red]{e}[/] - please enter the settings again")


def _number(kind: type) -> Callable[[str], int | float]:
    def convert(text: str):
        try:
            return kind(text.strip())
        except ValueError:
            word = "a whole number" if kind is int else "a number"
            raise ValueError(f"{text.strip()!r} is not {word}") from None

    return convert


class _LineStream:
    """Make a text stream answer like input(): no trailing newline (so an
    empty answer takes the default) and EOFError at the end (instead of
    endless empty answers)."""

    def __init__(self, stream: TextIO) -> None:
        self._stream = stream

    def readline(self) -> str:
        line = self._stream.readline()
        if line == "":
            raise EOFError
        return line.rstrip("\r\n")


class _Asker:
    """Prompts that re-ask until the answer is valid."""

    def __init__(self, console: Console, stream: TextIO | None) -> None:
        self.console = console
        self.stream = _LineStream(stream) if stream is not None else None

    def text(self, label: str, default: str | None = None) -> str:
        kwargs = {} if default is None else {"default": default}
        return Prompt.ask(label, console=self.console, stream=self.stream, **kwargs)

    def choice(self, label: str, choices: list[str], default: str) -> str:
        return Prompt.ask(
            label,
            console=self.console,
            stream=self.stream,
            choices=choices,
            default=default,
        )

    def confirm(self, label: str, default: bool) -> bool:
        return Confirm.ask(
            label, console=self.console, stream=self.stream, default=default
        )

    def until_valid(
        self, label: str, convert: Callable[[str], object], default: str | None = None
    ):
        while True:
            answer = self.text(label, default)
            try:
                return convert(answer)
            except (ValueError, OSError) as e:
                self.console.print(f"[red]{e}[/]")

    def int(self, label: str, minimum: int, default: str | None = None) -> int:
        def convert(text: str) -> int:
            value = _number(int)(text)
            if value < minimum:
                raise ValueError(f"must be at least {minimum}")
            return value

        return self.until_valid(label, convert, default)

    def int_list(self, label: str, default: str | None = None) -> list[int]:
        def convert(text: str) -> list[int]:
            values = [_number(int)(part) for part in text.split(",") if part.strip()]
            if not values or min(values) < 1:
                raise ValueError("give one or more whole numbers >= 1, e.g. 3 or 3, 2")
            return values

        return self.until_valid(label, convert, default)

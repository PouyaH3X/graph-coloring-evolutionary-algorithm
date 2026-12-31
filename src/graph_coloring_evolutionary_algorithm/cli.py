"""Command-line interface."""

import argparse
import dataclasses
import json
import sys
from pathlib import Path

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.genetic_algorithm import run_ga
from graph_coloring_evolutionary_algorithm.graph import interference_matrix
from graph_coloring_evolutionary_algorithm.io.input_file import Problem, read_problem
from graph_coloring_evolutionary_algorithm.io.solution import format_result, to_dict
from graph_coloring_evolutionary_algorithm.results import AllocationResult

_DEFAULTS = GAConfig()
_CHOICES = {
    "crossover": ["uniform", "one_point", "gpx"],
    "selection": ["tournament", "fps"],
}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="graph-coloring",
        description="Register allocation as graph coloring, solved with a genetic algorithm.",
    )
    p.add_argument(
        "input",
        nargs="?",
        help="problem file (L, n, V1..Vn live ranges, m); "
        "leave out to enter the problem interactively",
    )
    p.add_argument(
        "--m",
        action="append",
        metavar="M",
        help="register count(s) overriding the file; repeat or comma-separate",
    )
    p.add_argument(
        "--spill",
        action="store_true",
        help="when the answer is No, also run with R0 for spilled variables (Extra 2)",
    )
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    p.add_argument(
        "--plain",
        action="store_true",
        help="plain text even in a terminal (colored tables are used only when "
        "printing to a terminal)",
    )
    p.add_argument("--plot", metavar="DIR", help="save figures (Extra 1) in DIR")
    for f in dataclasses.fields(GAConfig):
        opt = "--" + f.name.replace("_", "-")
        default = getattr(_DEFAULTS, f.name)
        if f.name in _CHOICES:
            p.add_argument(
                opt,
                choices=_CHOICES[f.name],
                default=default,
                help=f"(default: {default})",
            )
        elif f.name == "seed":
            p.add_argument(
                opt, type=int, default=default, help="random seed (default: none)"
            )
        else:
            p.add_argument(
                opt, type=type(default), default=default, help=f"(default: {default})"
            )
    return p


def _parse_m(values: list[str]) -> list[int]:
    out = []
    for v in values:
        for part in v.split(","):
            try:
                out.append(int(part))
            except ValueError:
                raise ValueError(f"--m: expected integers, got {part!r}") from None
    if any(m < 1 for m in out):
        raise ValueError("--m values must be >= 1")
    return out


def _plot(problem: Problem, m_g, result: AllocationResult, directory: Path) -> None:
    from graph_coloring_evolutionary_algorithm import visualization as viz

    directory.mkdir(parents=True, exist_ok=True)
    tag = f"m{result.m}" + ("_spill" if result.allow_spill else "")
    viz.plot_live_ranges(
        problem.live_ranges,
        problem.lines,
        result.chromosome,
        directory / f"live_ranges_{tag}.png",
    )
    viz.plot_interference_graph(m_g, result.chromosome, directory / f"graph_{tag}.png")
    viz.plot_convergence(
        result.history,
        directory / f"convergence_{tag}.png",
        title=f"m = {result.m}" + (" (spill)" if result.allow_spill else ""),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:  # argparse already printed the message
        return 0 if e.code in (0, None) else 2

    try:
        config = GAConfig(
            **{f.name: getattr(args, f.name) for f in dataclasses.fields(GAConfig)}
        )
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.input is None:
        if not sys.stdin.isatty():
            print(
                "error: no input file given (run in a terminal for interactive mode)",
                file=sys.stderr,
            )
            return 2
        from graph_coloring_evolutionary_algorithm.interactive import run_interactive

        return run_interactive(config)

    try:
        problem = read_problem(args.input)
        registers = _parse_m(args.m) if args.m else problem.registers
    except (ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    pretty = not args.json and not args.plain and sys.stdout.isatty()
    return solve_and_report(
        problem,
        registers,
        config,
        spill=args.spill,
        plot_dir=args.plot,
        as_json=args.json,
        pretty=pretty,
    )


def solve_and_report(
    problem: Problem,
    registers: list[int],
    config: GAConfig,
    *,
    spill: bool = False,
    plot_dir: str | Path | None = None,
    as_json: bool = False,
    pretty: bool = False,
    console=None,
) -> int:
    """Run the GA for each m (and with R0 for each No if `spill`), print the
    results and save plots. Returns the exit code."""
    m_g = interference_matrix(problem.live_ranges)
    if pretty:
        from rich.console import Console

        from graph_coloring_evolutionary_algorithm.io import pretty as fancy

        console = console if console is not None else Console()
        console.print(fancy.render_problem(problem, m_g, config, registers))

    def solve(m: int, allow_spill: bool) -> AllocationResult:
        if not pretty:
            return run_ga(m_g, m, config, allow_spill=allow_spill)
        label = f"m = {m}" + (" with R0" if allow_spill else "")
        with fancy.ga_progress(console, label, config.generations) as on_generation:
            result = run_ga(
                m_g, m, config, allow_spill=allow_spill, on_generation=on_generation
            )
        console.print(fancy.render_result(result, problem))
        return result

    results: list[AllocationResult] = []
    for m in registers:
        result = solve(m, allow_spill=False)
        results.append(result)
        if spill and not result.success:
            results.append(solve(m, allow_spill=True))

    if plot_dir:
        try:
            for r in results:
                _plot(problem, m_g, r, Path(plot_dir))
        except ImportError as e:
            print(f"error: plotting unavailable ({e})", file=sys.stderr)
            return 2
        if pretty:
            console.print(f"[dim]Plots saved in {plot_dir}/[/]")

    if as_json:
        print(json.dumps([to_dict(r, problem) for r in results], indent=2))
    elif not pretty:
        print("\n\n".join(format_result(r, problem) for r in results))
    return 0

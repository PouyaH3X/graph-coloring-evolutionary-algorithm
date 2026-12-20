"""Terminal output with colors and tables (rich). Same content as
io/solution.format_result, plus a live-range bar per variable. Registers have
the same colors as in the PNG plots (visualization.register_color)."""

from collections.abc import Iterator
from contextlib import contextmanager

import numpy as np
from matplotlib.colors import to_hex
from rich.console import Console, Group
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table
from rich.text import Text

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.io.input_file import Problem
from graph_coloring_evolutionary_algorithm.results import AllocationResult
from graph_coloring_evolutionary_algorithm.visualization import register_color

MAX_BAR_WIDTH = 60


def register_style(register: int) -> str:
    return to_hex(register_color(register))


def render_problem(
    problem: Problem, m_g: np.ndarray, config: GAConfig, registers: list[int]
) -> Panel:
    edges = int(np.triu(m_g, k=1).sum())
    info = Table.grid(padding=(0, 2))
    info.add_column(style="bold")
    info.add_column()
    info.add_row("Code lines (L)", str(problem.lines))
    info.add_row("Variables (n)", str(problem.n_variables))
    info.add_row("Overlapping pairs", f"{edges} (edges of the interference graph)")
    info.add_row("Registers (m)", ", ".join(str(m) for m in registers))
    info.add_row(
        "GA",
        f"population {config.population_size}, up to {config.generations} generations, "
        f"{config.selection} selection, {config.crossover} crossover"
        + (f", seed {config.seed}" if config.seed is not None else ""),
    )
    return Panel(info, title="[bold]Register allocation[/]", title_align="left", border_style="cyan")


def render_result(result: AllocationResult, problem: Problem) -> Panel:
    if result.success:
        badge, color = " YES ", "green"
        summary = f"every variable has a register; [bold]{result.registers_used}[/] of {result.m} used"
    elif result.valid:  # valid only by spilling to R0
        badge, color = " SPILL ", "yellow"
        summary = (
            f"NO without spilling; valid with [bold]{len(result.spilled)}[/] variable(s) in R0, "
            f"{result.registers_used} of {result.m} registers used"
        )
    else:
        badge, color = " NO ", "red"
        summary = (
            f"no valid allocation found ({result.conflicts} clashing pair(s) left); "
            "the GA gives no proof that none exists"
        )

    title = Text.assemble(
        (badge, f"bold white on {color}"),
        f"  m = {result.m}",
        (" (spilling to R0 allowed)" if result.allow_spill else "", "dim"),
    )
    parts = [Text.from_markup(summary)]
    if result.valid:
        parts += [Text(), _allocation_table(result, problem)]
    if result.spilled:
        parts.append(Text("Spilled: " + ", ".join(f"V{v}" for v in result.spilled), style="yellow"))
    footer = (
        f"{result.generations_run} generations, "
        f"best fitness {result.history.best_fitness[-1]:.4f}" if len(result.history) else ""
    )
    return Panel(
        Group(*parts), title=title, title_align="left", border_style=color,
        subtitle=Text(footer, style="dim"), subtitle_align="right",
    )


def _allocation_table(result: AllocationResult, problem: Problem) -> Table:
    width = min(problem.lines - 1, MAX_BAR_WIDTH)
    ruler = f"1{str(problem.lines).rjust(width - 1)}" if width > 1 else "1"
    table = Table(box=None, pad_edge=False, header_style="bold dim")
    table.add_column("Var")
    table.add_column("Live", justify="right")
    table.add_column("Register")
    table.add_column(ruler, no_wrap=True)
    for i, ((f, e), reg) in enumerate(zip(problem.live_ranges, result.chromosome.tolist()), start=1):
        style = register_style(reg)
        name = Text("R0 spilled" if reg == 0 else f"R{reg}", style=f"bold {style}")
        table.add_row(f"V{i}", f"{f}..{e}", name, _bar(f, e, problem.lines, width, style, reg == 0))
    return table


def _bar(f: int, e: int, lines: int, width: int, style: str, spilled: bool) -> Text:
    """Column j covers code lines [1 + j*s, 1 + (j+1)*s]; filled where F..E covers it."""
    step = (lines - 1) / width
    bar = Text()
    for j in range(width):
        lo, hi = 1 + j * step, 1 + (j + 1) * step
        if f < hi and e > lo:
            bar.append("░" if spilled else "█", style=style)
        else:
            bar.append("·", style="dim")
    return bar


@contextmanager
def ga_progress(console: Console, description: str, total: int) -> Iterator:
    """Progress bar for one GA run; yields the on_generation callback for run_ga.
    Removed from the screen when the run ends."""
    with Progress(
        TextColumn("{task.description}"), BarColumn(), MofNCompleteColumn(),
        TextColumn("best fitness {task.fields[best]}"), TimeElapsedColumn(),
        console=console, transient=True,
    ) as progress:
        task = progress.add_task(description, total=total, best="-")

        def on_generation(generation, history):
            progress.update(task, completed=generation, best=f"{history.best_fitness[-1]:.4f}")

        yield on_generation

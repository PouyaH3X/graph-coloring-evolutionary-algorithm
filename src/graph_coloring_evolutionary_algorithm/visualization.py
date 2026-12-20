"""Plots for the program's inputs and outputs (Extra 1).

Figures use matplotlib's object API (Figure, no pyplot, so no GUI backend or
global state) and are written to PNG files; nothing is shown on screen.
"""

from pathlib import Path

import numpy as np
from matplotlib import colormaps
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from graph_coloring_evolutionary_algorithm.metrics import History

SPILL_COLOR = "#bdbdbd"
# tab10 without its grey (grey is reserved for R0), then tab20 for R10 and up.
_BASE = [c for i, c in enumerate(colormaps["tab10"].colors) if i != 7]
_EXTRA = colormaps["tab20"]


def register_color(register: int):
    """Same register -> same color in every plot. R0 (spilled) is grey."""
    if register == 0:
        return SPILL_COLOR
    if register <= len(_BASE):
        return _BASE[register - 1]
    return _EXTRA((register - len(_BASE) - 1) % 20)


def _register_name(register: int) -> str:
    return f"R{register}"


def _save(fig: Figure, path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    fig.clear()


def _register_legend_handles(chromosome: np.ndarray, circles: bool) -> list:
    handles = []
    for r in sorted({int(c) for c in chromosome}):
        if r == 0:
            label = "R0 (spilled)"
            if circles:
                handles.append(Line2D([], [], marker="o", linestyle="", markersize=10,
                                      markerfacecolor=SPILL_COLOR, markeredgecolor="black",
                                      markeredgewidth=1, label=label))
            else:
                handles.append(Patch(facecolor=SPILL_COLOR, edgecolor="black", hatch="//", label=label))
        elif circles:
            handles.append(Line2D([], [], marker="o", linestyle="", markersize=10,
                                  markerfacecolor=register_color(r), markeredgecolor="black",
                                  label=_register_name(r)))
        else:
            handles.append(Patch(facecolor=register_color(r), edgecolor="black", label=_register_name(r)))
    return handles


def plot_live_ranges(live_ranges: list[tuple[int, int]], lines: int,
                     chromosome: np.ndarray | None, path) -> None:
    """Gantt chart: one bar per variable from F to E; colored by register if given."""
    n = len(live_ranges)
    if chromosome is not None and len(chromosome) != n:
        raise ValueError("chromosome length must match the number of live ranges")

    fig = Figure(figsize=(10, max(2.5, 0.35 * n + 1.5)), layout="constrained")
    ax = fig.subplots()
    for i, (f, e) in enumerate(live_ranges):
        reg = int(chromosome[i]) if chromosome is not None else None
        if reg is None:
            color, hatch = "#4c78a8", None
        else:
            color, hatch = register_color(reg), ("//" if reg == 0 else None)
        ax.barh(i, e - f, left=f, height=0.6, color=color, edgecolor="black",
                linewidth=0.8, hatch=hatch)
        if reg is not None:
            ax.text((f + e) / 2, i, _register_name(reg), ha="center", va="center", fontsize=8)
    ax.set_yticks(range(n), [f"V{i + 1}" for i in range(n)])
    ax.invert_yaxis()
    ax.set_xlim(0.5, max(lines, 1) + 0.5)
    ax.set_xticks(range(1, lines + 1, max(1, lines // 25)))
    ax.set_xlabel("code line")
    ax.set_title("Live ranges" if chromosome is None else "Live ranges colored by register")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    if chromosome is not None:
        ax.legend(handles=_register_legend_handles(chromosome, circles=False),
                  loc="upper left", bbox_to_anchor=(1.01, 1.0), title="Register")
    _save(fig, path)


def plot_interference_graph(m_g: np.ndarray, chromosome: np.ndarray | None, path) -> None:
    """Variables on a circle, edges for overlaps; nodes colored by register."""
    n = m_g.shape[0]
    if chromosome is not None and len(chromosome) != n:
        raise ValueError("chromosome length must match the graph size")

    angles = 2 * np.pi * np.arange(n) / max(n, 1) + np.pi / 2
    xs, ys = np.cos(angles), np.sin(angles)

    fig = Figure(figsize=(8, 7), layout="constrained")
    ax = fig.subplots()
    conflicts = 0
    for i, j in zip(*np.nonzero(np.triu(m_g, k=1))):
        bad = (chromosome is not None and chromosome[i] == chromosome[j] and chromosome[i] != 0)
        conflicts += bool(bad)
        ax.plot([xs[i], xs[j]], [ys[i], ys[j]], color="red" if bad else "#888888",
                linewidth=2.2 if bad else 0.8, alpha=1.0 if bad else 0.6,
                zorder=2 if bad else 1)

    size = max(60, min(900, 9000 / max(n, 1)))
    fontsize = 9 if n <= 30 else 6
    for i in range(n):
        reg = int(chromosome[i]) if chromosome is not None else None
        if reg is None:
            face, edge, style = "#4c78a8", "black", "solid"
        elif reg == 0:
            face, edge, style = SPILL_COLOR, "black", "dashed"
        else:
            face, edge, style = register_color(reg), "black", "solid"
        ax.scatter(xs[i], ys[i], s=size, facecolor=face, edgecolor=edge, linestyle=style,
                   linewidth=1.5, zorder=3)
        ax.text(xs[i], ys[i], f"V{i + 1}", ha="center", va="center", fontsize=fontsize, zorder=4)

    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.25, 1.25)
    ax.set_aspect("equal")
    ax.axis("off")
    title = "Interference graph"
    if chromosome is not None:
        title += f" ({conflicts} conflicting edge{'s' if conflicts != 1 else ''})"
    ax.set_title(title)
    handles = _register_legend_handles(chromosome, circles=True) if chromosome is not None else []
    if conflicts:
        handles.append(Line2D([], [], color="red", linewidth=2.2, label="conflict"))
    if handles:
        fig.legend(handles=handles, loc="outside right upper",
                   title="Register" if chromosome is not None else None)
    _save(fig, path)


def plot_convergence(history: History, path, title: str = "") -> None:
    """Best and mean fitness / objective per generation (x = generation, 1-based)."""
    if len(history) == 0:
        raise ValueError("history is empty: nothing to plot")
    gens = np.arange(1, len(history) + 1)

    fig = Figure(figsize=(10, 4), layout="constrained")
    ax_f, ax_o = fig.subplots(1, 2)
    for ax, best, mean, name in (
        (ax_f, history.best_fitness, history.mean_fitness, "Fitness"),
        (ax_o, history.best_objective, history.mean_objective, "Objective"),
    ):
        ax.plot(gens, best, label="best", color="tab:blue", linewidth=1.8)
        ax.plot(gens, mean, label="mean", color="tab:orange", linewidth=1.5)
        ax.set_xlabel("generation")
        ax.set_ylabel(name.lower())
        ax.set_title(f"{name} per generation")
        ax.grid(linestyle=":", alpha=0.5)
        ax.legend()
    if title:
        fig.suptitle(title)
    _save(fig, path)

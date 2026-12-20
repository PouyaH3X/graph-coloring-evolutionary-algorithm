"""Format an allocation result as text (Yes/No, register per variable,
registers used) or as a JSON-serialisable dict."""

from graph_coloring_evolutionary_algorithm.io.input_file import Problem
from graph_coloring_evolutionary_algorithm.results import AllocationResult


def _reg(color: int) -> str:
    return f"R{color}"


def format_result(result: AllocationResult, problem: Problem) -> str:
    """Plain-text report. A GA "No" means no allocation was found, not a proof
    that none exists."""
    spill = result.allow_spill
    spilled = result.spilled
    header = f"m = {result.m}" + (" (spilling to R0 allowed)" if spill else "")

    if not result.valid:
        return f"{header}: NO (no valid allocation found; the GA gives no proof that none exists)"
    if not spill and not result.success:  # defensive: cannot happen without R0
        return f"{header}: NO (no valid allocation found)"

    if spilled:
        head = f"{header}: NO without spilling; valid with {len(spilled)} spilled variable(s)"
    else:
        head = f"{header}: YES"

    out = [head]
    for i, color in enumerate(result.chromosome.tolist(), start=1):
        suffix = " (spilled)" if color == 0 else ""
        out.append(f"  V{i} -> {_reg(color)}{suffix}")
    out.append(f"  Registers used: {result.registers_used}")
    if spilled:
        out.append("  Spilled variables: " + ", ".join(f"V{v}" for v in spilled))
    return "\n".join(out)


def to_dict(result: AllocationResult, problem: Problem) -> dict:
    return {
        "m": result.m,
        "allow_spill": result.allow_spill,
        "answer": "YES" if result.success else "NO",
        "valid": result.valid,
        "conflicts": result.conflicts,
        "allocation": {
            f"V{i}": _reg(c) for i, c in enumerate(result.chromosome.tolist(), start=1)
        },
        "registers_used": result.registers_used,
        "spilled": [f"V{v}" for v in result.spilled],
        "generations_run": result.generations_run,
    }

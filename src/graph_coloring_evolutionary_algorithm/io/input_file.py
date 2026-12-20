"""Read a problem in the format of the course's sample inputs:

    L: 20
    n: 9
    V1: 1..4
    ...
    m: 2

`m` may list several register counts ("m: 5, m: 4" or "m: 5, 4"); the problem
is then solved once per value. Blank lines and lines starting with # are ignored.
"""

import re
from dataclasses import dataclass
from pathlib import Path

_LINE = re.compile(r"^\s*([A-Za-z]+)(\d*)\s*:\s*(.+?)\s*$")
_RANGE = re.compile(r"^(\d+)\s*\.\.\s*(\d+)$")


@dataclass(frozen=True)
class Problem:
    lines: int                          # L
    live_ranges: list[tuple[int, int]]  # index i -> V(i+1): (F, E)
    registers: list[int]                # one or more values of m

    @property
    def n_variables(self) -> int:
        return len(self.live_ranges)


def parse_problem(text: str) -> Problem:
    lines = n = None
    ranges: dict[int, tuple[int, int]] = {}
    registers: list[int] = []

    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = _LINE.match(line)
        if not match:
            raise ValueError(f"line {lineno}: cannot read {raw!r}")
        key, index, value = match.group(1), match.group(2), match.group(3)

        if key == "L" and not index:
            lines = _int(value, lineno)
        elif key == "n" and not index:
            n = _int(value, lineno)
        elif key == "m" and not index:
            # "5, m: 4" or "5, 4"
            for part in value.split(","):
                part = re.sub(r"^\s*m\s*:", "", part).strip()
                registers.append(_int(part, lineno))
        elif key == "V" and index:
            r = _RANGE.match(value)
            if not r:
                raise ValueError(f"line {lineno}: expected F..E, got {value!r}")
            i = int(index)
            if i in ranges:
                raise ValueError(f"line {lineno}: V{i} given twice")
            ranges[i] = (int(r.group(1)), int(r.group(2)))
        else:
            raise ValueError(f"line {lineno}: unknown key {key}{index!r}")

    if lines is None or n is None or not registers:
        raise ValueError("input must give L, n and m")
    if sorted(ranges) != list(range(1, n + 1)):
        raise ValueError(f"expected live ranges for V1..V{n}, got {sorted(ranges)}")
    for i, (f, e) in sorted(ranges.items()):
        if not 1 <= f < e <= lines:
            raise ValueError(f"V{i}: need 1 <= F < E <= L, got {f}..{e} with L={lines}")
    for m in registers:
        if m < 1:
            raise ValueError(f"m must be >= 1, got {m}")

    return Problem(lines, [ranges[i] for i in range(1, n + 1)], registers)


def read_problem(path: str | Path) -> Problem:
    return parse_problem(Path(path).read_text(encoding="utf-8"))


def _int(value: str, lineno: int) -> int:
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"line {lineno}: expected an integer, got {value!r}") from None

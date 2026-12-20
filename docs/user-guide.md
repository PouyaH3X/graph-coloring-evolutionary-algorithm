# User guide

How to install and run the register allocator, what the input looks like, and how to read the output.
How the algorithm works is in [design.md](design.md).

## Install

You need [uv](https://docs.astral.sh/uv/) and Python 3.14. From the repository root:

```sh
uv sync            # creates .venv and installs dependencies
uv run pytest      # optional: run the test suite
```

All commands below are run from the repository root.

## Input format

A problem is a text file in the format of the course's sample inputs ([`examples/`](examples/)):

```text
L: 8
n: 4
V1: 2..7
V2: 1..4
V3: 5..8
V4: 3..6
m: 3, m: 2
```

| Line | Meaning | Rule |
|---|---|---|
| `L: 8` | number of lines of intermediate code | integer |
| `n: 4` | number of variables, named V1..Vn | integer, and every V1..Vn must appear exactly once |
| `Vi: F..E` | live range of variable Vi: from line F to line E | `1 <= F < E <= L` |
| `m: 3, m: 2` | number of registers. Several values are solved one after the other. `m: 3, 2` also works | integers >= 1 |

- Blank lines and lines starting with `#` are ignored. The `Vi` lines may be in any order.
- Two live ranges **overlap** if `Fa < Eb` and `Fb < Ea`. Ranges that only share an endpoint (`1..4` and `4..6`) do
  not overlap; this rule comes from the assignment.
- An invalid file is rejected with a message saying what is wrong, for example `line 3: expected F..E, got '1-2'` or
  `V1: need 1 <= F < E <= L, got 3..2 with L=4`.

## Running

There are two ways to run it. Both use the same algorithm and print the same results.

### With an input file

```sh
uv run graph-coloring docs/examples/input4.txt
```

Nothing is asked. Everything not in the file comes from the options below and their defaults.

### Interactive

```sh
uv run graph-coloring
```

The program asks for each input in turn:

1. **Input file.** Type a path, or press Enter for the first sample. Type `type` to enter the problem by hand: L, n,
   then each live range as `F..E`.
2. **Registers m.** The file's values are the default. Several values can be given, comma-separated.
3. **Retry with R0?** Same as `--spill`.
4. **Change the GA settings?** If yes, it asks for each setting, with its current value as the default.
5. **Save plots?** If yes, it asks for a folder (default `outputs/`).

It then shows the results and asks whether to solve another problem. An invalid answer is explained and asked again.
Ctrl+C quits.

Interactive mode needs a terminal. Without an input file and without a terminal (for example with piped input), the
program stops with an error.

## Options

| Option | Meaning |
|---|---|
| `--m 4,5` | register counts to try instead of the file's `m`. It can be repeated (`--m 4 --m 5`) |
| `--spill` | **Extra 2.** When the answer for some m is NO, run again with register R0 allowed. Variables in R0 are left out of the allocation (spilled), and the run keeps their number as small as it can |
| `--plot DIR` | **Extra 1.** Save three plots for each run in DIR (see [Plots](#plots)) |
| `--json` | print the results as JSON |
| `--plain` | plain text even in a terminal |
| `--seed N` | random seed, for a reproducible run |
| `--help` | list every option with its default |

GA settings, with their defaults (the meaning of each is in [design.md](design.md#parameters)):

| Option | Default | Option | Default |
|---|---|---|---|
| `--population-size` | 60 | `--selection {tournament,fps}` | tournament |
| `--generations` | 300 | `--tournament-size` | 3 |
| `--stall-generations` | 80 | `--elitism` | 2 |
| `--crossover {uniform,one_point}` | uniform | `--alpha` | 0.8 |
| `--crossover-rate` | 0.9 | `--beta` | 0.2 |
| `--mutation-rate` | 0.05 | `--gamma` | 0.3 |
| `--conflict-mutation-rate` | 0.5 | `--merge-mutation-rate` | 0.1 |

Exit code: 0 when the program ran, whatever the answer. 2 for an invalid file, option or setting.

## Output

The answer for each m has the three parts the assignment asks for:

- **YES / NO**: whether the GA found an allocation into the m registers with no two simultaneously live variables
  sharing a register.
- **The register of each variable** (for YES).
- **The number of registers used** (for YES). It can be smaller than m: the GA also minimises it.

A **NO** means the GA found no valid allocation, not that none exists. For an interval graph like this one, the true
minimum is the largest number of variables live at the same time. The sample answers were checked against it
([results.md](results.md)).

### In a terminal

```text
╭─  YES   m = 3 ─────────────────────────────────────────────────╮
│ every variable has a register; 3 of 3 used                     │
│                                                                │
│ Var  Live  Register  1     8                                   │
│ V1   2..7  R3        ·█████·                                   │
│ V2   1..4  R2        ███····                                   │
│ V3   5..8  R2        ····███                                   │
│ V4   3..6  R1        ··███··                                   │
╰─────────────────────────── 81 generations, best fitness 0.8824 ─╯
```

Each m gets a panel with a badge:

| Badge | Meaning |
|---|---|
| green **YES** | every variable has a register 1..m |
| red **NO** | no valid allocation found. The panel says how many overlapping pairs still share a register |
| yellow **SPILL** | with `--spill`: valid only after moving some variables to R0. They are listed, and their bars are grey `░` |

The bar shows each live range over the code lines 1..L, in the color of its register (the same colors as the plots).
A progress bar shows the generation while the GA runs.

### Plain text

This is printed when the output is not a terminal, or with `--plain`:

```text
m = 3: YES
  V1 -> R3
  V2 -> R2
  V3 -> R2
  V4 -> R1
  Registers used: 3

m = 2: NO (no valid allocation found; the GA gives no proof that none exists)

m = 2 (spilling to R0 allowed): NO without spilling; valid with 1 spilled variable(s)
  V1 -> R2
  V2 -> R1
  V3 -> R1
  V4 -> R0 (spilled)
  Registers used: 2
  Spilled variables: V4
```

### JSON

`--json` prints one object per run:

```json
{
  "m": 2, "allow_spill": true, "answer": "NO", "valid": true, "conflicts": 0,
  "allocation": {"V1": "R2", "V2": "R1", "V3": "R1", "V4": "R0"},
  "registers_used": 2, "spilled": ["V4"], "generations_run": 81
}
```

`answer` is YES only when the allocation is valid and nothing is spilled. `valid` is true when no overlapping pair
shares a register.

### Plots

`--plot DIR` (or answering yes to "Save plots?") writes three PNGs per run. A run with R0 gets a `_spill` suffix:

| File | Shows |
|---|---|
| `live_ranges_m3.png` | each live range as a bar over the code lines, colored by register |
| `graph_m3.png` | the interference graph: one node per variable, an edge per overlap, nodes colored by register. Clashing edges would be red |
| `convergence_m3.png` | best and mean fitness (left) and objective (right) for each generation |

Examples are in [results.md](results.md). `outputs/` is meant for this: git ignores everything in it.

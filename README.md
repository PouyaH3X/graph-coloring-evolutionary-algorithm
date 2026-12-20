# Register allocation by graph coloring with a genetic algorithm

Course project (Evolutionary Computation). A compiler has `m` registers and `n` variables, each live over one range of
code lines `Fi..Ei`. Variables that are live at the same time need different registers, and as few registers as
possible should be used. Each variable is a vertex, overlapping live ranges are edges, registers are colors, and a
genetic algorithm searches for a coloring.

Full spec: [`docs/project definition/project-definition.md`](docs/project%20definition/project-definition.md)
(English transcription of the course PDFs in the same folder).

## Setup

Needs [uv](https://docs.astral.sh/uv/) and Python 3.14.

```sh
uv sync
uv run pytest
```

## Usage

Input file, in the format of the course's sample inputs (`examples/input1..4.txt`):

```text
L: 8
n: 4
V1: 2..7
V2: 1..4
V3: 5..8
V4: 3..6
m: 3, m: 2
```

Or run it without a file for interactive mode:

```sh
uv run graph-coloring
```

It asks for an input file (the samples are listed; Enter takes the first) or `type` to enter the problem by hand (L, n, each live range as `F..E`,
then m), whether to retry with R0 when the answer is No, whether to change the GA settings, and whether to save plots (and where).
Then it shows the results and offers to solve another problem. Invalid answers are explained and asked again;
Ctrl+C quits.

These questions are the interactive form of the options below: with an input file on the command line nothing is
asked, and R0 (`--spill`), plots (`--plot DIR`) and GA settings come from the options and their defaults.

Two live ranges overlap if `Fa < Eb` and `Fb < Ea`; ranges that only share an endpoint do not. Several `m` values are
solved one after the other.

```sh
uv run graph-coloring examples/input4.txt --seed 1 --spill
```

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

In a terminal the output is shown as colored panels: a YES / NO / SPILL badge, a table of variable, live range and
register, and a bar per live range over the code lines in the register's color, plus a progress bar while the GA runs.
When the output is piped or redirected, it is the plain text above. `--plain` forces plain text in a terminal.

Options (all have defaults; see `uv run graph-coloring --help`):

| Option | Meaning |
|---|---|
| `--m 4,5` | register counts to try instead of the file's `m` |
| `--spill` | Extra 2: when the answer is No, run again with register R0, where a variable is left out of the allocation |
| `--plot DIR` | Extra 1: save the live ranges and interference graph colored by register, and the convergence plot (best and mean fitness and objective per generation) |
| `--json` | machine-readable output |
| `--plain` | plain text even in a terminal |
| `--seed N` | reproducible run |
| `--population-size`, `--generations`, `--stall-generations`, `--selection {tournament,fps}`, `--tournament-size`, `--crossover {uniform,one_point}`, `--crossover-rate`, `--mutation-rate`, `--conflict-mutation-rate`, `--merge-mutation-rate`, `--elitism`, `--alpha`, `--beta`, `--gamma` | GA parameters |

## Algorithm

- **Chromosome:** one integer per variable, its register `1..m` (`0..m` with `--spill`, where 0 is R0).
- **Objective** (minimised), fitness `1 / (1 + objective)`:
  `alpha * conflicts + beta * (registers used - 1)/(n - 1) + gamma * spilled/n`.
  With `alpha > beta + gamma`, one clashing pair always costs more than any number of registers or spills, so valid
  allocations come first.
- **Selection:** tournament (default) or fitness-proportional (roulette wheel).
- **Crossover:** uniform (default) or one-point.
- **Mutation:**
  - random reset, per gene;
  - conflict mutation: move one clashing variable to the register least used by its neighbours;
  - merge mutation: empty one register, moving its variables to the remaining registers. This is what makes the
    register count go down.
- **Replacement:** generational with elitism. The run stops after `generations`, or earlier once the best valid
  allocation has not improved for `stall-generations`.
- **Result:** the best valid allocation found (fewest spilled, then fewest registers). The answer is YES if it uses
  registers `1..m` with no clash.

A NO answer means the GA found no valid allocation, not that none exists.

## Results on the sample inputs

These are the exact answers, found by brute force. The GA matched them in 30 of 30 runs for every case
(seeds 0–29, default parameters).

| Input | Fewest registers needed | Answer | With `--spill` |
|---|---|---|---|
| 1 | 2 | m=2: YES | |
| 2 | 5 | m=5: YES, m=4: NO | m=4: 1 variable spilled |
| 3 | 2 | m=2: YES | |
| 4 | 3 | m=3: YES, m=2: NO | m=2: 1 variable spilled (V1 or V4) |

## Layout

```text
src/graph_coloring_evolutionary_algorithm/
  io/input_file.py      parse the input format
  graph.py              live ranges -> interference (adjacency) matrix
  fitness.py            objective and fitness
  initialization.py     random initial population
  operators/            selection, crossover, mutation
  genetic_algorithm.py  run_ga: the GA loop
  config.py             GAConfig: GA parameters
  metrics.py            per-generation history (for the convergence plot)
  results.py            AllocationResult
  io/solution.py        text and JSON output
  io/pretty.py          colored terminal output (rich)
  visualization.py      plots (Extra 1)
  cli.py                command line
  interactive.py        interactive mode (no input file)
tests/unit, tests/integration
examples/               the four sample inputs from the course
```

# Register allocation by graph coloring with a genetic algorithm

Course project (Evolutionary Computation). A compiler has `m` registers and `n` variables, each live over a range of
code lines. Variables live at the same time need different registers, using as few registers as possible. Each
variable is a vertex, overlapping live ranges are edges and registers are colors. A genetic algorithm searches for
a coloring.

The program answers **YES/NO** for each `m` and, for YES, prints the **register of each variable** and the **number
of registers used**. Both extras are implemented:

- **Extra 1:** plots of the input, the output and the convergence.
- **Extra 2:** when the answer is NO, a retry with register R0, where variables are spilled.

## Quick start

Needs [uv](https://docs.astral.sh/uv/) and Python 3.14.

```sh
uv sync
uv run graph-coloring                                        # interactive: asks for the problem and options
uv run graph-coloring docs/examples/input4.txt --spill       # solve a file; retry NO answers with R0
uv run graph-coloring docs/examples/input4.txt --plot outputs # also save plots in outputs/
uv run pytest                                                # run the tests
```

```text
m = 3: YES
  V1 -> R3
  V2 -> R2
  V3 -> R2
  V4 -> R1
  Registers used: 3
```

In a terminal the results are shown as colored panels, with a live-range bar for each variable.

## Documentation

- [User guide](docs/user-guide.md): input format, interactive and file mode, options, output, plots
- [Design](docs/design.md): encoding, fitness, operators, GA loop, R0, parameters, code layout
- [Results](docs/results.md): exact answers vs the GA on the samples, larger problems, plots
- [Assignment](docs/assignment/project-definition.md): the course spec, in English, with the original PDFs

## Layout

```text
src/graph_coloring_evolutionary_algorithm/   the code (see docs/design.md#code-layout)
tests/                                       unit and integration tests
docs/                                        documentation, sample inputs, assignment, images
outputs/                                     default folder for plots (ignored by git)
```

# Design

How the register allocation problem is turned into graph coloring and solved with a genetic algorithm (GA).
Running the program is covered in [user-guide.md](user-guide.md), the assignment in
[assignment/project-definition.md](assignment/project-definition.md).

## From register allocation to graph coloring

The assignment gives n variables, each live over one range of code lines `Fi..Ei`, and m registers. Variables that
are live at the same time need different registers, and as few registers as possible should be used.

- **Vertex:** one per variable.
- **Edge:** between two variables whose live ranges overlap, `Fa < Eb and Fb < Ea`. Ranges that only share an
  endpoint do not overlap, as the assignment specifies. This is `graph.interference_matrix`, which returns a
  symmetric 0/1 adjacency matrix.
- **Color:** a register. A valid allocation is a proper coloring: no edge has two ends of the same color.
- **Goal:** a proper coloring with colors from 1..m that uses as few colors as possible.

Graphs built from intervals like this are *interval graphs*. Their chromatic number equals the largest number of
ranges live at one point. That number is easy to compute, so the GA's answers on the samples could be checked
against the exact optimum ([results.md](results.md)). The GA does not use this fact itself, so it works on any
graph.

## Encoding

A chromosome is an integer array of length n. Gene i is the register of variable V(i+1):

```text
V1 V2 V3 V4
[3, 2, 2, 1]   ->  V1 in R3, V2 and V3 in R2, V4 in R1
```

Genes take values 1..m. With R0 allowed (Extra 2, `--spill`), genes take 0..m, and 0 means the variable is spilled:
left out of the allocation. The initial population is uniform random over that range
(`initialization.init_population`).

## Objective and fitness

`fitness.Evalute_Fitness` scores a chromosome with three terms (minimised):

```text
objective = alpha * conflicts
          + beta  * (registers_used - 1) / (n - 1)
          + gamma * spilled / n                      (only when R0 is allowed)
fitness   = 1 / (1 + objective)                      (in (0, 1], 1 = best)
```

- `conflicts`: edges whose two ends have the same register. Spilled variables never conflict.
- `registers_used`: distinct registers in use, R0 not counted.
- `spilled`: variables in R0.

The default weights are `alpha = 0.8`, `beta = 0.2`, `gamma = 0.3`. The register and spill terms are each at most
`beta` and `gamma`. With `alpha > beta + gamma`, a single conflict therefore always costs more than any number of
registers or spills. So validity comes first, then fewer spills, then fewer registers.

**Why conflicts are not normalised.** The first version divided conflicts by the largest possible edge count
`n(n-1)/2`. On larger graphs that made a conflict cheaper than a register: for n = 60, one conflict cost 0.00045 and
one register 0.0034, so the GA could prefer an invalid coloring. In 3 of 5 runs on a random 60-variable problem it
found no valid allocation. After this change and the merge mutation (below), which were measured together, all 5 runs
were valid. The GA now uses `normalize_conflicts=False`. The normalised form is still the default of
`Evalute_Fitness`, so the original unit tests are unchanged.

## Operators

### Selection (`operators/selection.py`)

Both return the indices of the chosen parents.

- **Tournament** (default): draw `tournament_size` individuals at random and keep the fittest. Selection pressure
  does not depend on how close the fitness values are. That matters here, because fitness values cluster near 1.
- **Fitness-proportional (roulette wheel):** pick individual i with probability `fitness_i / sum(fitness)`.
  The last cumulative value is pinned to 1.0. Otherwise a rounding gap could leave a parent unselected and shrink
  the population, which was a bug in the first version.

### Crossover (`operators/crossover.py`)

Applied to each pair of parents with probability `crossover_rate`; otherwise the children are copies.

- **Uniform** (default): each gene comes from either parent with probability 1/2. Variable order in the input
  carries no meaning, so a cut point has no special advantage.
- **One-point:** swap the tails after a random cut.

### Mutation (`operators/mutation.py`)

Each child goes through three mutations, in this order:

1. **Random reset:** each gene, with probability `min(mutation_rate, 1/n)`, gets a different random register (0 included
   when R0 is allowed). This keeps diversity.
   The cap keeps this at about one gene per child. Without it the damage grows with n while repair (step 3)
   fixes at most one variable, and no valid allocation was found from about 150 variables up.
2. **Merge** (probability `merge_mutation_rate`): pick a used register and empty it, moving each of its variables to
   the remaining register used by the fewest of its neighbours. This is how the number of registers goes down.
   Changing one gene at a time almost never empties a register, because the colorings in between are worse.
   Before this operator and the unnormalised conflict term were added (measured together), input 1 with m = 5 used 3
   registers in 8 of 20 runs. After, it used the optimum 2 in 20 of 20.
3. **Conflict repair** (probability `conflict_mutation_rate`): pick one variable that clashes with a neighbour and
   move it to the register (1..m) used by the fewest of its neighbours. This is a min-conflicts local search step.

## The GA loop (`genetic_algorithm.run_ga`)

```text
population <- random
repeat for each generation:
    evaluate objective and fitness; record best and mean (for the convergence plot)
    remember the best valid allocation so far (fewest spilled, then fewest registers)
    stop if a valid allocation exists and has not improved for stall_generations,
         or after the last generation
    next population <- the `elitism` fittest, copied
                       + children: select parents -> crossover -> reset -> merge -> repair
return the best valid allocation found, or the fittest invalid one if none was found
```

- The returned allocation is the best *valid* one ever seen, not the best individual of the last generation, so a
  good solution can't be lost.
- Without a valid allocation, the run goes to the last generation (default 300). That is why NO answers take longer.
- The `answer` is YES when the returned allocation is valid and nothing is spilled.

### Extra 2: register R0

With `--spill`, each m whose answer is NO is solved a second time with genes 0..m and the `gamma` term on. A
coloring with every variable in R0 is valid but costs `gamma`, so the GA moves variables out of R0 as long as they
fit. The result tells which variables must be spilled for the rest to fit in m registers. On both NO samples it finds
the minimum, 1 variable.

## Parameters

| Parameter | Default | Effect |
|---|---|---|
| `population_size` | 60 | individuals per generation |
| `generations` | 300 | upper limit on generations |
| `stall_generations` | 80 | stop once the best valid allocation has not improved for this many generations |
| `selection`, `tournament_size` | tournament, 3 | parent selection, see above |
| `crossover`, `crossover_rate` | uniform, 0.9 | see above |
| `mutation_rate` | 0.05 | per-gene probability of random reset, capped at 1/n |
| `merge_mutation_rate` | 0.1 | per-child probability of the merge mutation |
| `conflict_mutation_rate` | 0.5 | per-child probability of conflict repair |
| `elitism` | 2 | best individuals copied unchanged into the next generation |
| `alpha`, `beta`, `gamma` | 0.8, 0.2, 0.3 | objective weights; keep `alpha > beta + gamma` |
| `seed` | none | random seed for a reproducible run |

The defaults were set by hand on the four samples and checked on random interval graphs (see
[results.md](results.md)). They are not the result of a systematic parameter study. `GAConfig` rejects invalid
values, such as rates outside [0, 1] or `elitism >= population_size`.

## Code layout

```text
src/graph_coloring_evolutionary_algorithm/   the Python package (imported by this name)
  io/input_file.py      parse and validate the input format             -> Problem
  graph.py              live ranges -> interference (adjacency) matrix
  initialization.py     random initial population
  fitness.py            objective and fitness (Evalute_Fitness)
  operators/            selection.py, crossover.py, mutation.py
  genetic_algorithm.py  run_ga: the GA loop                             -> AllocationResult
  config.py             GAConfig: all GA parameters, validated
  metrics.py            History: best/mean fitness and objective per generation
  results.py            AllocationResult: allocation, validity, spilled, registers used
  io/solution.py        plain-text and JSON output
  io/pretty.py          colored terminal output (rich)
  visualization.py      the three plots (matplotlib)
  cli.py                command line; interactive.py: prompts when no file is given
tests/unit, tests/integration, tests/fixtures
docs/                   these docs, examples/ (sample inputs), assignment/ (course PDFs + English spec), images/
outputs/                default folder for plots; ignored by git
```

The package sits in `src/<package name>/` (the standard "src layout"). The folder name is the import name and the
entry point of the `graph-coloring` command. With the modules directly in `src/`, names like `io` would clash with
Python's standard library.

### Tests

```sh
uv run pytest                 # all tests (~300, under a minute)
uv run ruff check src tests   # lint
```

- Unit tests cover parsing, graph construction, fitness, each operator, the configuration and output formatting.
- Integration tests check the four samples against the exact answers with fixed seeds, and run the CLI and the
  interactive mode end to end.

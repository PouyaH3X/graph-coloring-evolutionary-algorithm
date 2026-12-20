# Results

The GA's answers on the four course sample inputs ([`examples/`](examples/)), compared with the exact answers, plus
how it behaves on larger problems. All runs use the default parameters ([design.md](design.md#parameters)).

## Exact answers

These were found by brute force: every assignment of registers to variables was tried. The minimum number of
registers also equals the largest number of variables live at one time, as it must for an interval graph.

| Input | Overlapping pairs (edges) | Fewest registers | Answer | Fewest variables in R0 (Extra 2) |
|---|---|---|---|---|
| 1 | a chain V1–V2–…–V9 | 2 | m=2: YES | — |
| 2 | all 10 pairs (nested ranges, complete graph K5) | 5 | m=5: YES; m=4: NO | m=4: 1 |
| 3 | V1–V5, V2–V5, V5–V7, V7–V6, V6–V3, V6–V4 (a tree) | 2 | m=2: YES | — |
| 4 | V1–V2, V1–V3, V1–V4, V2–V4, V3–V4 | 3 | m=3: YES; m=2: NO | m=2: 1 (V1 or V4) |

## GA reliability on the samples

Each case was run 30 times (seeds 0–29). A run counts as matching when its YES/NO answer is right, a YES uses the
fewest registers, and with R0 it spills the fewest variables.

| Case | Matching runs | With `--spill`: runs spilling exactly 1 |
|---|---|---|
| input 1, m=2 | 30 / 30 | |
| input 2, m=5 | 30 / 30 | |
| input 2, m=4 | 30 / 30 (NO) | 30 / 30 |
| input 3, m=2 | 30 / 30 | |
| input 4, m=3 | 30 / 30 | |
| input 4, m=2 | 30 / 30 (NO) | 30 / 30 |

With more registers than needed, the GA still finds the minimum. In 20 runs each, input 1 with m=5 used 2 registers,
input 3 with m=6 used 2, and input 4 with m=4 used 3, in every run.

The integration tests (`tests/integration/test_genetic_algorithm.py`) check the same answers with fixed seeds.

## Larger problems

These are random interval graphs (L = 100, ranges up to 25 lines long), with m set 3 above the true minimum χ. There
were 5 runs per graph (seeds 0–4):

| Variables | χ (exact) | Registers used by the GA | Valid | Time per run |
|---|---|---|---|---|
| 30 | 7 | 7, 7, 8, 8, 8 | 5 / 5 | about 0.5 s |
| 60 | 12 | 14, 13, 12, 13, 12 | 5 / 5 | about 1 s |

Every run was valid. On the larger graphs the GA is close to the minimum but does not always reach it. These are
spot checks, not a systematic study.

## Plots (Extra 1)

The plots below are from `--seed 1` runs.

### Input 4, m = 3: YES, 3 registers

Live ranges colored by register. V2 and V3 share R2 because V2 ends at line 4 and V3 starts at line 5.

![Live ranges, input 4, m = 3](images/input4_m3_live_ranges.png)

The interference graph. The two triangles V1–V2–V4 and V1–V3–V4 are why 3 registers are needed.

![Interference graph, input 4, m = 3](images/input4_m3_graph.png)

### Input 4, m = 2 with R0: V4 spilled

With 2 registers there is no valid allocation. Spilling V4 to R0 (grey, dashed) breaks both triangles, and the rest
fits.

![Live ranges, input 4, m = 2 with R0](images/input4_m2_spill_live_ranges.png)

![Interference graph, input 4, m = 2 with R0](images/input4_m2_spill_graph.png)

### Input 2, m = 5: the complete graph

All five ranges are nested, so every pair overlaps and each variable needs its own register.

![Interference graph, input 2, m = 5](images/input2_m5_graph.png)

### Convergence

Best and mean fitness (left) and objective (right) per generation, for input 1 with m = 2. The samples are small, so
the best allocation appears in the first generations. The run then stops after `stall_generations` (80) without
improvement. The mean stays below the best because mutation keeps the population diverse.

![Convergence, input 1, m = 2](images/input1_m2_convergence.png)

Plots for the other runs are in [`images/`](images/).

## Reproducing

```sh
uv run graph-coloring docs/examples/input4.txt --seed 1 --spill --plot outputs
```

This prints the answers for m = 3 and m = 2 (with R0) and writes the plots to `outputs/`. The 30-run and large-graph
checks were run with short scripts that are not in the repository. They call `run_ga` with `GAConfig(seed=s)` in a
loop.

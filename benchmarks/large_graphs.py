"""Benchmark the GA on large graphs against exact answers.

    uv run python -m benchmarks.large_graphs                  # everything
    uv run python -m benchmarks.large_graphs scaling --seeds 5 --sizes 50 100 200 400
    uv run python -m benchmarks.large_graphs ablation

scaling    default settings (and gpx) as n grows
ablation   change one suspect at a time, to see which one causes the failures
spill      R0 mode, against the fewest spills possible
operators  conflicts added to an already valid coloring by one child's mutations

Times are wall time per run with `--jobs` runs in parallel: compare rows, not machines.
"""

import argparse
import os
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

from benchmarks import graphs
from graph_coloring_evolutionary_algorithm import genetic_algorithm as ga
from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.operators import mutation

SLACK = 3  # registers offered above the minimum, as in docs/results.md

VARIANTS = {
    "default": {},
    "gpx": {"crossover": "gpx"},
    "generations x5": {"generations": 1500},
    "population x5": {"population_size": 300},
    "repair always": {"conflict_mutation_rate": 1.0},
    "no merge": {"merge_mutation_rate": 0.0},
    "per-vertex merge": {"merge": "per-vertex"},
    "mutation 1/n": {"mutation_rate": "1/n"},
    "mutation 1/n + per-vertex merge": {"mutation_rate": "1/n", "merge": "per-vertex"},
    "mutation 1/n + gpx": {"mutation_rate": "1/n", "crossover": "gpx"},
}


def per_vertex_merge(ch, m_g, rng):
    """merge_mutation as it was in 1ca17f0: every vertex picks its own best register."""
    child = np.array(ch, copy=True)
    used = np.unique(child[child != 0])
    if used.size < 2:
        return child
    removed = rng.choice(used)
    others = used[used != removed]
    for v in rng.permutation(np.flatnonzero(child == removed)):
        neighbour_colors = child[np.nonzero(m_g[v])[0]]
        clashes = np.array([np.count_nonzero(neighbour_colors == c) for c in others])
        child[v] = rng.choice(others[clashes == clashes.min()])
    return child


def _run(job):
    key, n, dense, seed, variant, spill = job
    options = dict(VARIANTS[variant])
    # set in this worker process only
    ga.merge_mutation = (
        per_vertex_merge if options.pop("merge", None) else mutation.merge_mutation
    )
    if options.get("mutation_rate") == "1/n":
        options["mutation_rate"] = 1 / n

    ranges = graphs.random_ranges(n, 100 + seed, dense)
    m_g, least = graphs.matrix(ranges), graphs.min_registers(ranges)
    m = max(1, least - SLACK) if spill else least + SLACK
    start = time.perf_counter()
    result = ga.run_ga(m_g, m, GAConfig(seed=seed, **options), allow_spill=spill)
    seconds = time.perf_counter() - start
    excess = (
        len(result.spilled) - graphs.min_spills(ranges, m)
        if spill
        else result.registers_used - least
    )
    return key, (result.valid, result.conflicts, excess, result.generations_run, seconds)


def _table(title, excess_name, jobs, workers):
    rows = defaultdict(list)
    with ProcessPoolExecutor(workers) as pool:
        for key, row in pool.map(_run, jobs):
            rows[key].append(row)
    print(f"\n## {title}\n")
    print(f"| graph | n | variant | valid | conflicts | {excess_name} | generations | s/run |")
    print("|---|---|---|---|---|---|---|---|")
    for (kind, n, variant), runs in rows.items():
        valid = [r for r in runs if r[0]]
        # an invalid coloring's register count means nothing, so leave it out
        excess = f"+{np.mean([r[2] for r in valid]):.1f}" if valid else "-"
        print(
            f"| {kind} | {n} | {variant} | {len(valid)}/{len(runs)} "
            f"| {np.mean([r[1] for r in runs]):.1f} | {excess} "
            f"| {np.mean([r[3] for r in runs]):.0f} | {np.mean([r[4] for r in runs]):.1f} |"
        )


def _jobs(sizes, seeds, variants, kinds=("sparse", "dense"), spill=False):
    return [
        ((kind, n, v), n, kind == "dense", s, v, spill)
        for kind in kinds for n in sizes for v in variants for s in range(seeds)
    ]


def child_damage(n: int, mutation_rate: float, repeats: int = 200) -> tuple[float, float]:
    """Mean genes reset, and mean conflicts left after reset + one repair, starting
    from a valid coloring. A search can only settle where this stays near zero."""
    ranges = graphs.random_ranges(n, 100)
    m_g, start = graphs.matrix(ranges), graphs.optimal_coloring(ranges)
    m = int(start.max()) + SLACK
    i, j = np.nonzero(np.triu(m_g, 1))
    rng = np.random.default_rng(0)
    resets, conflicts = [], []
    for _ in range(repeats):
        child = mutation.random_reset_mutation(start, mutation_rate, 1, m, rng)
        resets.append(np.count_nonzero(child != start))
        child = mutation.conflict_mutation(child, m_g, m, rng)
        conflicts.append(np.count_nonzero(child[i] == child[j]))
    return float(np.mean(resets)), float(np.mean(conflicts))


def _operators(sizes):
    print("\n## operators: one child of a valid coloring\n")
    print("| n | mutation_rate | genes reset | conflicts left after 1 repair |")
    print("|---|---|---|---|")
    for n in sizes:
        for label, rate in (("0.05", 0.05), ("1/n", 1 / n)):
            resets, conflicts = child_damage(n, rate)
            print(f"| {n} | {label} | {resets:.1f} | {conflicts:.1f} |")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("suite", nargs="?", default="all",
                        choices=["all", "scaling", "ablation", "spill", "operators"])
    parser.add_argument("--sizes", type=int, nargs="+")
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--jobs", type=int, default=os.cpu_count())
    args = parser.parse_args()

    def wanted(name):
        return args.suite in ("all", name)

    if wanted("operators"):
        _operators(args.sizes or [50, 100, 200, 400, 800])
    if wanted("scaling"):
        jobs = _jobs(args.sizes or [30, 60, 100, 150, 200, 300], args.seeds, ["default", "gpx"])
        _table("scaling: m = minimum + 3", "extra registers", jobs, args.jobs)
    if wanted("ablation"):
        jobs = _jobs(args.sizes or [200], args.seeds, VARIANTS, kinds=("sparse",))
        _table("ablation: m = minimum + 3", "extra registers", jobs, args.jobs)
    if wanted("spill"):
        variants = ["default", "mutation 1/n", "mutation 1/n + per-vertex merge"]
        jobs = _jobs(args.sizes or [60, 100, 200], args.seeds, variants, ("sparse",), spill=True)
        _table("spill (R0): m = minimum - 3", "extra spills", jobs, args.jobs)


if __name__ == "__main__":
    main()

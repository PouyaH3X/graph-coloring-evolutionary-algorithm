"""Generational GA with elitism for register allocation as graph coloring."""

from collections.abc import Callable

import numpy as np

from graph_coloring_evolutionary_algorithm.config import GAConfig
from graph_coloring_evolutionary_algorithm.fitness import Evalute_Fitness
from graph_coloring_evolutionary_algorithm.initialization import init_population
from graph_coloring_evolutionary_algorithm.metrics import History
from graph_coloring_evolutionary_algorithm.operators.crossover import CROSSOVERS
from graph_coloring_evolutionary_algorithm.operators.mutation import (
    conflict_mutation,
    merge_mutation,
    random_reset_mutation,
)
from graph_coloring_evolutionary_algorithm.operators.selection import SELECTIONS
from graph_coloring_evolutionary_algorithm.results import AllocationResult


def run_ga(
    m_g: np.ndarray,
    m: int,
    config: GAConfig | None = None,
    allow_spill: bool = False,
    rng: np.random.Generator | None = None,
    on_generation: Callable[[int, History], None] | None = None,
) -> AllocationResult:
    """Search for a coloring of `m_g` with registers 1..m.

    With allow_spill (Extra 2) a variable may also get register R0 (color 0):
    it is then left out, and the search minimises how many are left out.

    The returned chromosome is the best valid one found (fewest spilled, then
    fewest registers); if none was valid, the one with the best fitness.
    """
    config = config if config is not None else GAConfig()
    m_g = np.asarray(m_g)
    n = m_g.shape[0]
    rng = rng if rng is not None else np.random.default_rng(config.seed)
    min_color = 0 if allow_spill else 1
    evaluator = Evalute_Fitness(
        m_g=m_g,
        max_colors=m,
        nodes=n,
        alpha=config.alpha,
        beta=config.beta,
        gamma=config.gamma if allow_spill else 0.0,
        normalize_conflicts=False,
    )
    select = SELECTIONS[config.selection]
    select_kwargs = (
        {"size": config.tournament_size} if config.selection == "tournament" else {}
    )
    crossover = CROSSOVERS[config.crossover]

    population = init_population(config.population_size, n, m, rng, min_color)
    history = History()
    best_valid, best_valid_key = None, None
    best_any, best_any_fitness = None, -1.0
    stall = 0
    generation = 0

    for generation in range(1, config.generations + 1):
        objectives = np.array([evaluator.objective(ch) for ch in population])
        fitnesses = 1.0 / (objectives + 1.0)
        history.record(fitnesses, objectives)
        if on_generation is not None:
            on_generation(generation, history)

        improved = False
        for ch, fit in zip(population, fitnesses):
            if fit > best_any_fitness:
                best_any, best_any_fitness = ch, fit
            if evaluator._of1(ch) == 0:
                key = (evaluator._of3(ch), evaluator._of2(ch))
                if best_valid_key is None or key < best_valid_key:
                    best_valid, best_valid_key = ch, key
                    improved = True
        stall = 0 if improved else stall + 1
        if best_valid is not None and stall >= config.stall_generations:
            break
        if generation == config.generations:
            break

        population = _next_generation(
            population,
            fitnesses,
            m_g,
            m,
            min_color,
            config,
            select,
            select_kwargs,
            crossover,
            rng,
        )

    chosen = best_valid if best_valid is not None else best_any
    return AllocationResult(
        m=m,
        allow_spill=allow_spill,
        chromosome=np.array(chosen, copy=True),
        conflicts=evaluator._of1(chosen),
        history=history,
        generations_run=generation,
    )


def _next_generation(
    population,
    fitnesses,
    m_g,
    m,
    min_color,
    config,
    select,
    select_kwargs,
    crossover,
    rng,
):
    size = config.population_size
    # At most one reset per child on average: a fixed per-gene rate adds more conflicts
    # on a large graph than the single repair per child can remove.
    mutation_rate = min(config.mutation_rate, 1 / len(m_g))
    elite_idx = np.argsort(fitnesses)[::-1][: config.elitism]
    next_pop = [population[i].copy() for i in elite_idx]

    n_children = size - len(next_pop)
    parents = select(fitnesses, n_children + n_children % 2, rng, **select_kwargs)
    for a, b in zip(parents[0::2], parents[1::2]):
        if rng.random() < config.crossover_rate:
            if config.crossover == "gpx":
                children = crossover(
                    population[a],
                    population[b],
                    rng,
                    m_g=m_g,
                    allow_spill=(min_color == 0),
                )

            else:
                children = crossover(population[a], population[b], rng)

        else:
            children = (population[a].copy(), population[b].copy())
        for child in children:
            if len(next_pop) == size:
                break
            child = random_reset_mutation(
                child, mutation_rate, min_color, m, rng
            )
            if rng.random() < config.merge_mutation_rate:
                child = merge_mutation(child, m_g, rng)
            if rng.random() < config.conflict_mutation_rate:
                child = conflict_mutation(child, m_g, m, rng)
            next_pop.append(child)
    return next_pop

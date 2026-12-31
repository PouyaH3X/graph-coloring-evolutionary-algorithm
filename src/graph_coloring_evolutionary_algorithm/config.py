from dataclasses import dataclass


@dataclass(frozen=True)
class GAConfig:
    """Parameters of the evolutionary algorithm (the project's
    "EA parameters" input). Defaults were tuned on the four sample inputs."""

    population_size: int = 60
    generations: int = 300
    # stop early when the best valid allocation has not improved for this many generations
    stall_generations: int = 80
    crossover: str = "uniform"  # "uniform" | "one_point"
    crossover_rate: float = 0.9
    mutation_rate: float = 0.05  # per gene, random reset; run_ga caps it at 1/n
    conflict_mutation_rate: float = 0.5  # per child, move one clashing variable
    merge_mutation_rate: float = 0.1  # per child, empty one register
    selection: str = "tournament"  # "tournament" | "fps"
    tournament_size: int = 3
    elitism: int = 2
    # objective = alpha*conflicts + beta*(registers-1)/(n-1) + gamma*spilled/n
    # keep alpha > beta + gamma so that any conflict costs more than any allocation
    alpha: float = 0.8
    beta: float = 0.2
    gamma: float = 0.3
    seed: int | None = None

    def __post_init__(self) -> None:
        if self.population_size < 2:
            raise ValueError("population_size must be >= 2")
        if self.generations < 1:
            raise ValueError("generations must be >= 1")
        if self.stall_generations < 1:
            raise ValueError("stall_generations must be >= 1")
        if not 0 <= self.elitism < self.population_size:
            raise ValueError("elitism must be in 0..population_size-1")
        for name in (
            "crossover_rate",
            "mutation_rate",
            "conflict_mutation_rate",
            "merge_mutation_rate",
        ):
            if not 0.0 <= getattr(self, name) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")
        if self.tournament_size < 1:
            raise ValueError("tournament_size must be >= 1")
        if self.crossover not in ("uniform", "one_point", "gpx"):
            raise ValueError(f"unknown crossover {self.crossover!r}")
        if self.selection not in ("tournament", "fps"):
            raise ValueError(f"unknown selection {self.selection!r}")
        if min(self.alpha, self.beta, self.gamma) < 0:
            raise ValueError("alpha, beta and gamma must be >= 0")

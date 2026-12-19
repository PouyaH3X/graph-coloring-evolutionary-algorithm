"""Per-generation statistics, for the convergence plot (Extra 1)."""

from dataclasses import dataclass, field

import numpy as np


@dataclass
class History:
    best_fitness: list[float] = field(default_factory=list)
    mean_fitness: list[float] = field(default_factory=list)
    best_objective: list[float] = field(default_factory=list)
    mean_objective: list[float] = field(default_factory=list)

    def record(self, fitnesses: np.ndarray, objectives: np.ndarray) -> None:
        self.best_fitness.append(float(fitnesses.max()))
        self.mean_fitness.append(float(fitnesses.mean()))
        self.best_objective.append(float(objectives.min()))
        self.mean_objective.append(float(objectives.mean()))

    def __len__(self) -> int:
        return len(self.best_fitness)

from dataclasses import dataclass

import numpy as np

from graph_coloring_evolutionary_algorithm.metrics import History


@dataclass
class AllocationResult:
    """Outcome of one GA run for one register count m."""

    m: int
    allow_spill: bool
    chromosome: np.ndarray  # register per variable, 1..m (0 = R0 / spilled)
    conflicts: int          # clashing pairs in `chromosome`; 0 means valid
    history: History
    generations_run: int

    @property
    def valid(self) -> bool:
        return self.conflicts == 0

    @property
    def spilled(self) -> list[int]:
        """Variable numbers (1-based) assigned to R0."""
        return [int(i) + 1 for i in np.flatnonzero(self.chromosome == 0)]

    @property
    def success(self) -> bool:
        """The project's Yes/No: every variable got a register 1..m with no clash."""
        return self.valid and not self.spilled

    @property
    def registers_used(self) -> int:
        return len(set(self.chromosome.tolist()) - {0})

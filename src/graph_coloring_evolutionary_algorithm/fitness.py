import numpy as np

# Color 0 stands for register R0 (spill, Extra 2): such a vertex is left out of
# the allocation, so it is never in conflict and does not count as a used color.
SPILL = 0


class Evalute_Fitness:
    def __init__(
        self,
        m_g: np.ndarray,
        nodes: int,
        alpha: float,
        beta: float,
        gamma: float = 0.0,
    ) -> None:
        self.m_g = np.asarray(m_g)
        self.nodes = nodes
        self.max_edges = (nodes*(nodes-1))/2
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        # Each edge once, as (i, j) with i < j.
        self._edges_i, self._edges_j = np.nonzero(np.triu(self.m_g, k=1))

    def _of1(self, ch) -> int:
        """Number of edges whose two ends have the same (non-spilled) color."""
        ch = np.asarray(ch)
        same = ch[self._edges_i] == ch[self._edges_j]
        not_spilled = ch[self._edges_i] != SPILL
        return int(np.count_nonzero(same & not_spilled))

    def _of2(self, ch) -> int:
        """Number of distinct colors (registers) used, R0 excluded."""
        return len(set(np.asarray(ch).tolist()) - {SPILL})

    def _of3(self, ch) -> int:
        """Number of spilled vertices (assigned to R0)."""
        return int(np.count_nonzero(np.asarray(ch) == SPILL))

    def objective(self, ch) -> float:
        ch = np.asarray(ch)
        if ch.shape != (self.nodes,):
            raise ValueError(
                f"chromosome length {ch.size} does not match {self.nodes} vertices"
            )
        if self.nodes <= 1:
            # No edges and nothing to normalise: one color, no conflicts.
            return self.gamma * self._of3(ch)
        OF1 = self.alpha * (self._of1(ch)/self.max_edges)
        OF2 = self.beta * ((max(self._of2(ch), 1) - 1)/(self.nodes-1))
        OF3 = self.gamma * (self._of3(ch)/self.nodes)
        return OF1+OF2+OF3

    def fitness(self, ch) -> float:
        fitness = 1 / (self.objective(ch) + 1)
        return fitness

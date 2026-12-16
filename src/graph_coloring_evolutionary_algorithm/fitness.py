import numpy as np


class Evalute_Fitness:
    def __init__(self, m_g: np.ndarray, nodes: int, alpha: float, beta: float) -> None:
        self.m_g = m_g
        self.nodes = nodes
        self.max_edges = (nodes*(nodes-1))/2
        self.alpha = alpha
        self.beta = beta

    def _of1(self, ch: np.ndarray) -> int:
        count = 0
        # for ch in population[0]:
        for i in range(0, self.nodes-1):
            for j in range(i+1, self.nodes):
                if self.m_g[i][j] == 1:
                    if ch[i] == ch[j]:
                        count += 1
        return count

    def _of2(self, ch) -> int:
        return len(set(ch))

    def objective(self, ch: np.ndarray) -> float:
        OF1 = self.alpha * (self._of1(ch)/self.max_edges)
        OF2 = self.beta * ((self._of2(ch) - 1)/(self.nodes-1))
        return OF1+OF2

    def fitness(self, ch: np.ndarray) -> float:
        fitness = 1 / (self.objective(ch) + 1)
        return fitness

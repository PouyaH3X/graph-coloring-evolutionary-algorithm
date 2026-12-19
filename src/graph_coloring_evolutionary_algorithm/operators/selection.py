from typing import Any
import random


def selection(popu: dict[Any, dict[Any, Any]]):
    indexes = list(popu.keys())
    sum = popu[indexes[-1]]['cumulative_fitness']

    usum = 0
    for ind in indexes:
        usum += (popu[ind]['fitness']/sum)
        popu[ind]['cumulative_fitness'] = usum

    mediate_popu = []
    for i in indexes:
        r = random.random()
        for ind in indexes:

            if popu[ind]['cumulative_fitness'] >= r:
                mediate_popu.append(ind)
                break
    return mediate_popu

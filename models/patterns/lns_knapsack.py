"""Large neighbourhood search for the knapsack problem (examples/lns_knapsack.ipynb, chapters/lns.md).

A greedy solution is improved: some packed items are removed, and a small knapsack problem over them and some random
other items fills the free capacity. The instance has 1000 items instead of a million and was drawn with the upstream
function and seed 0. The search is random, so its result is only compared with the greedy value and the optimum.
"""

import csv
import math
import random
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "knapsack_lns.csv"
RATIO, ITERATIONS, SUBPROBLEM_SIZE, REMOVED = 0.1, 10, 200, 20


class Knapsack:
    """One model for all subproblems: only the candidate items and the capacity change."""

    def __init__(self, items):
        self.m = m = gp.Container()
        self.i = i = gp.Set(m, "i", records=range(len(items)), description="items")
        self.candidate = candidate = gp.Set(m, "candidate", domain=i)
        weight = gp.Parameter(m, "weight", domain=i, records=[(k, w) for k, (w, _) in enumerate(items)])
        value = gp.Parameter(m, "value", domain=i, records=[(k, v) for k, (_, v) in enumerate(items)])
        self.capacity = gp.Parameter(m, "capacity", records=0)
        self.x = x = gp.Variable(m, "x", type="binary", domain=i)
        limit = gp.Equation(m, "limit")
        limit[...] = gp.Sum(candidate[i], weight[i] * x[i]) <= self.capacity
        objective = gp.Sum(candidate[i], value[i] * x[i])
        self.model = gp.Model(m, "knapsack", equations=[limit], problem="MIP", sense="max", objective=objective)

    def solve(self, candidates, capacity):
        self.candidate.setRecords(sorted(candidates))
        self.capacity.setRecords(capacity)
        self.model.solve(options=gp.Options(relative_optimality_gap=0))
        assert self.model.status == gp.ModelStatus.OptimalGlobal
        level = self.x.toDict()
        return [k for k in candidates if level.get(str(k), 0) > 0.5]


def solve():
    with DATA.open() as file:
        items = [(int(row["weight"]), int(row["value"])) for row in csv.DictReader(file)]
    capacity = math.ceil(sum(w for w, _ in items) * RATIO)

    def value(chosen):
        return sum(items[k][1] for k in chosen)

    solution, free = [], capacity
    for k, (weight, _) in enumerate(items):
        if weight <= free:
            solution.append(k)
            free -= weight
    greedy = value(solution)

    generator = random.Random(1)
    knapsack = Knapsack(items)
    for _ in range(ITERATIONS):
        removed = generator.sample(solution, min(REMOVED, len(solution)))
        kept = [k for k in solution if k not in removed]
        others = [k for k in range(len(items)) if k not in solution]
        candidates = removed + generator.sample(others, SUBPROBLEM_SIZE - len(removed))
        repaired = kept + knapsack.solve(candidates, capacity - sum(items[k][0] for k in kept))
        assert value(repaired) >= value(solution)
        solution = repaired
    optimum = value(knapsack.solve(list(range(len(items))), capacity))
    return {
        "greedy": greedy,
        "optimum": optimum,
        "lns": value(solution),
        "lns_between_greedy_and_optimum": greedy < value(solution) <= optimum,
    }


if __name__ == "__main__":
    print(solve())

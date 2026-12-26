"""Knapsack with a second objective: least weight with 95 % of the best value (chapters/coding_patterns.md).

The same class is used in examples/patterns_multi_objective.ipynb with a random instance of 800 items.
"""

from math import ceil

import gamspy as gp

WEIGHTS = [23, 31, 29, 44, 53, 38, 63, 85, 89, 82]
VALUES = [92, 57, 49, 68, 60, 43, 67, 84, 87, 72]
CAPACITY, RATIO = 165, 0.95


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(WEIGHTS)), description="items")
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    x = gp.Variable(m, "x", type="binary", domain=i)
    total_weight, total_value = gp.Sum(i, weight[i] * x[i]), gp.Sum(i, value[i] * x[i])
    capacity = gp.Equation(m, "capacity")
    capacity[...] = total_weight <= CAPACITY
    options = gp.Options(relative_optimality_gap=0)
    best = gp.Model(m, "best", equations=[capacity], problem="MIP", sense="max", objective=total_value)
    best.solve(options=options)
    assert best.status == gp.ModelStatus.OptimalGlobal
    highest = round(best.objective_value)
    keep = gp.Equation(m, "keep")
    keep[...] = total_value >= ceil(highest * RATIO)
    light = gp.Model(m, "light", equations=[capacity, keep], problem="MIP", sense="min", objective=total_weight)
    light.solve(options=options)
    assert light.status == gp.ModelStatus.OptimalGlobal
    return {"value": highest, "least_weight": light.objective_value}


if __name__ == "__main__":
    print(solve())

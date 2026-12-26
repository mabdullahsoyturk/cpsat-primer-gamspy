"""Two knapsacks with a common weight limit (chapters/coding_patterns.md, Variable Containers).

Upstream only sketches the class and has no instance. The items are those of the multi-objective knapsack of the same
chapter; the capacities are chosen here.
"""

import gamspy as gp

WEIGHTS = [23, 31, 29, 44, 53, 38, 63, 85, 89, 82]
VALUES = [92, 57, 49, 68, 60, 43, 67, 84, 87, 72]
CAPACITY, CAPACITY_TOTAL = {"a": 100, "b": 95}, 180


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(WEIGHTS)), description="items")
    k = gp.Set(m, "k", records=list(CAPACITY), description="knapsacks")
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    capacity = gp.Parameter(m, "capacity", domain=k, records=list(CAPACITY.items()))
    x = gp.Variable(m, "x", type="binary", domain=[i, k])
    fits = gp.Equation(m, "fits", domain=k)
    fits[k] = gp.Sum(i, weight[i] * x[i, k]) <= capacity[k]
    total = gp.Equation(m, "total")
    total[...] = gp.Sum([i, k], weight[i] * x[i, k]) <= CAPACITY_TOTAL
    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(k, x[i, k]) <= 1
    objective = gp.Sum([i, k], value[i] * x[i, k])
    model = gp.Model(m, "two", equations=[fits, total, once], problem="MIP", sense="max", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

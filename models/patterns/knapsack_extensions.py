"""Knapsack that is extended after the first solve (chapters/coding_patterns.md, Solver Class).

First two items may no longer be packed together, as in the class `KnapsackSolver` of upstream.
"""

import gamspy as gp

WEIGHTS, VALUES, CAPACITY = [1, 2, 3], [4, 5, 6], 3
PROHIBITED = (0, 1)


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(WEIGHTS)), description="items")
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    x = gp.Variable(m, "x", type="binary", domain=i)
    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= CAPACITY
    pair = gp.Set(m, "pair", domain=i, records=list(PROHIBITED))
    not_both = gp.Equation(m, "not_both")
    not_both[...] = gp.Sum(pair[i], x[i]) <= 1
    values = {}
    for name, equations in {"original": [capacity], "without_pair": [capacity, not_both]}.items():
        model = gp.Model(m, name, equations=equations, problem="MIP", sense="max", objective=gp.Sum(i, value[i] * x[i]))
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values[name] = model.objective_value
    return values


if __name__ == "__main__":
    print(solve())

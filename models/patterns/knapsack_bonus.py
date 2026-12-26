"""Knapsack with a bonus for pairs of items (chapters/coding_patterns.md, Lazy Variable Construction).

Upstream has no instance. The items are those of the multi-objective knapsack of the same chapter; the bonuses are
chosen here. The class in the chapter does not add the capacity constraint; it is part of the model here.
"""

import gamspy as gp

WEIGHTS = [23, 31, 29, 44, 53, 38, 63, 85, 89, 82]
VALUES = [92, 57, 49, 68, 60, 43, 67, 84, 87, 72]
CAPACITY = 165
BONUS = [(3, 7, 40), (4, 9, 120), (1, 6, 30)]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(WEIGHTS)), description="items")
    j = gp.Alias(m, "j", i)
    weight = gp.Parameter(m, "weight", domain=i, records=list(enumerate(WEIGHTS)))
    value = gp.Parameter(m, "value", domain=i, records=list(enumerate(VALUES)))
    pair = gp.Set(m, "pair", domain=[i, j], records=[row[:2] for row in BONUS])
    bonus = gp.Parameter(m, "bonus", domain=[i, j], records=BONUS)
    x = gp.Variable(m, "x", type="binary", domain=i)
    both = gp.Variable(m, "both", type="binary", domain=[i, j], description="both items are packed")
    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= CAPACITY
    link = gp.Equation(m, "link", domain=[i, j])
    link[pair[i, j]] = x[i] + x[j] >= 2 * both[i, j]
    objective = gp.Sum(i, value[i] * x[i]) + gp.Sum(pair[i, j], bonus[i, j] * both[i, j])
    model = gp.Model(m, "bonus_model", equations=[capacity, link], problem="MIP", sense="max", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

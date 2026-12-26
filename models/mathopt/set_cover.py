"""Weighted set cover (chapters/mathopt.md)."""

import gamspy as gp

SUBSETS = {"S1": [1, 2, 3], "S2": [2, 4], "S3": [3, 5, 6], "S4": [1, 4, 6], "S5": [2, 5], "S6": [4, 5, 6]}
COST = {"S1": 4, "S2": 2, "S3": 3, "S4": 3, "S5": 2, "S6": 4}


def solve():
    m = gp.Container()
    u = gp.Set(m, "u", records=range(1, 7), description="elements")
    s = gp.Set(m, "s", records=list(SUBSETS), description="subsets")
    contains = gp.Set(m, "contains", domain=[s, u], records=[(k, e) for k, row in SUBSETS.items() for e in row])
    cost = gp.Parameter(m, "cost", domain=s, records=list(COST.items()))
    pick = gp.Variable(m, "pick", type="binary", domain=s)
    cover = gp.Equation(m, "cover", domain=u)
    cover[u] = gp.Sum(contains[s, u], pick[s]) >= 1
    objective = gp.Sum(s, cost[s] * pick[s])
    model = gp.Model(m, "set_cover", equations=[cover], problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

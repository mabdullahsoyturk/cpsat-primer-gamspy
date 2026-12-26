"""An objective with negated literals (chapters/modelling.md, Objectives).

Upstream uses `~x[i]`, which is 1 - x[i], for the odd positions.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(10))
    x = gp.Variable(m, "x", type="binary", domain=i)
    even = gp.math.mod(i.val, 2) == 0
    objective = gp.Sum(i.where[even], i.val * x[i]) + gp.Sum(i.where[~even], i.val * (1 - x[i]))
    model = gp.Model(m, "literals", problem="MIP", sense="min", objective=objective)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    # x[0] has the coefficient 0 and is left out.
    return {"objective": model.objective_value, "x": [round(v) for v in x.toDense()[1:]]}


if __name__ == "__main__":
    print(solve())

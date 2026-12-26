"""A linear expression with a domain that has holes (chapters/modelling.md, Domains and Combinations).

10 x + 5 y must be 20, 50 or 100. The snippet has no objective; 3 x + y is maximized to compare a value.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    for variable in (x, y):
        variable.lo, variable.up = -100, 100
    k = gp.Set(m, "k", records=[20, 50, 100], description="allowed values")
    chosen = gp.Variable(m, "chosen", type="binary", domain=k)
    one = gp.Equation(m, "one")
    one[...] = gp.Sum(k, chosen[k]) == 1
    expression = gp.Equation(m, "expression")
    expression[...] = 10 * x + 5 * y == gp.Sum(k, k.val * chosen[k])
    model = gp.Model(m, "domain", equations=[one, expression], problem="MIP", sense="max", objective=3 * x + y)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

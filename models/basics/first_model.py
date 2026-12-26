"""First example: two integer variables and one constraint (chapters/example.md)."""

import gamspy as gp


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    x.up, y.up = 100, 100
    limit = gp.Equation(m, "limit")
    limit[...] = x + y <= 30
    model = gp.Model(m, "first", equations=[limit], problem="MIP", sense="max", objective=30 * x + 50 * y)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "x": x.toValue(), "y": y.toValue()}


if __name__ == "__main__":
    print(solve())

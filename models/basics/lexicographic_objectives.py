"""Optimize a second objective without losing on the first one (chapters/modelling.md, Objectives)."""

import gamspy as gp


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["x", "y", "z"])
    var = gp.Variable(m, "var", type="integer", domain=v)
    var.lo[v], var.up[v] = -100, 100
    x, y, z = var["x"], var["y"], var["z"]
    limit = gp.Equation(m, "limit")
    limit[...] = x + 10 * y - 2 * z <= 100
    first, second = 30 * x + 50 * y, 10 * x + 20 * y + 30 * z

    options = gp.Options(relative_optimality_gap=0)
    stage_1 = gp.Model(m, "stage_1", equations=[limit], problem="MIP", sense="max", objective=first)
    stage_1.solve(options=options)
    assert stage_1.status == gp.ModelStatus.OptimalGlobal
    best = round(stage_1.objective_value)
    keep = gp.Equation(m, "keep", description="fix the first objective")
    keep[...] = first == best
    stage_2 = gp.Model(m, "stage_2", equations=[limit, keep], problem="MIP", sense="min", objective=second)
    stage_2.solve(options=options)
    assert stage_2.status == gp.ModelStatus.OptimalGlobal
    return {"first_objective": best, "second_objective": stage_2.objective_value}


if __name__ == "__main__":
    print(solve())

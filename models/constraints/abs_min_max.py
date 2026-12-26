"""Absolute value, maximum and minimum of integer variables (chapters/modelling.md).

CP-SAT has equality constraints for |x + z|, max(x, y - 1, z) and min(x, y - 1, z). Here a binary selects the term that
attains the value. The snippet has no objective; |x + z| + min - 2 max is maximized to compare a value.
"""

import gamspy as gp

BOUND = 100


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["x", "y", "z"])
    var = gp.Variable(m, "var", type="integer", domain=v)
    var.lo[v], var.up[v] = -BOUND, BOUND
    shift = gp.Parameter(m, "shift", domain=v, records=[("y", -1)])
    absolute = gp.Variable(m, "absolute", type="positive", description="|x + z|")
    absolute.up = 2 * BOUND
    largest = gp.Variable(m, "largest", description="max(x, y - 1, z)")
    smallest = gp.Variable(m, "smallest", description="min(x, y - 1, z)")
    sign = gp.Variable(m, "sign", type="binary", description="x + z >= 0")
    is_max = gp.Variable(m, "is_max", type="binary", domain=v)
    is_min = gp.Variable(m, "is_min", type="binary", domain=v)

    total = var["x"] + var["z"]
    rules = {
        "abs_1": absolute >= total,
        "abs_2": absolute >= -total,
        "abs_3": absolute <= total + 4 * BOUND * (1 - sign),
        "abs_4": absolute <= -total + 4 * BOUND * sign,
        "one_max": gp.Sum(v, is_max[v]) == 1,
        "one_min": gp.Sum(v, is_min[v]) == 1,
    }
    for name, rule in rules.items():
        gp.Equation(m, name)[...] = rule
    term = var[v] + shift[v]
    big = 2 * BOUND + 1
    gp.Equation(m, "max_1", domain=v)[v] = largest >= term
    gp.Equation(m, "max_2", domain=v)[v] = largest <= term + big * (1 - is_max[v])
    gp.Equation(m, "min_1", domain=v)[v] = smallest <= term
    gp.Equation(m, "min_2", domain=v)[v] = smallest >= term - big * (1 - is_min[v])
    model = gp.Model(
        m,
        "relations",
        equations=m.getEquations(),
        problem="MIP",
        sense="max",
        objective=absolute + smallest - 2 * largest,
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

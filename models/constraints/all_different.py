"""Different integers (chapters/modelling.md, All Different).

Every value is taken by at most one expression. Upstream also requires v[i] + i to be different for ten variables. The
snippet has no objective, so the sum of x, y, z is maximized and a weighted sum of v is maximized.
"""

import gamspy as gp


def different(names, values, offset, weight):
    m = gp.Container()
    i = gp.Set(m, "i", records=names, description="variables")
    k = gp.Set(m, "k", records=values, description="values of the variables")
    t = gp.Set(m, "t", records=[f"t{v}" for v in range(min(values), max(values) + max(offset) + 1)])
    hits = [(name, v, f"t{v + shift}") for name, shift in zip(names, offset) for v in values]
    hit = gp.Set(m, "hit", domain=[i, k, t], records=hits, description="expression of i has the value t")
    w = gp.Parameter(m, "w", domain=i, records=list(zip(names, weight)))
    x = gp.Variable(m, "x", type="binary", domain=[i, k])
    one_value = gp.Equation(m, "one_value", domain=i)
    one_value[i] = gp.Sum(k, x[i, k]) == 1
    once = gp.Equation(m, "once", domain=t)
    once[t] = gp.Sum(hit[i, k, t], x[i, k]) <= 1
    objective = gp.Sum([i, k], w[i] * k.val * x[i, k])
    model = gp.Model(m, "different", equations=[one_value, once], problem="MIP", sense="max", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return round(model.objective_value)


def solve():
    return {
        "xyz": different(["x", "y", "z"], range(-100, 101), [0, 0, 0], [1, 1, 1]),
        "with_offsets": different(
            [f"v{k}" for k in range(10)], range(11), list(range(10)), [k % 3 - 1 for k in range(10)]
        ),
    }


if __name__ == "__main__":
    print(solve())

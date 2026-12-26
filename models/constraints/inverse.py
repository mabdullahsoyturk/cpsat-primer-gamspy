"""Two permutations that are inverse to each other (chapters/modelling.md, Element/Array Constraints).

With x[i, j] = 1 if v[i] = j, the inverse permutation w is the transposed matrix. The snippet has no objective; a
weighted sum of v and w is maximized to compare a value.
"""

import gamspy as gp

V_WEIGHTS, W_WEIGHTS = [3, 1, 4, 1, 5, 9], [2, 7, 1, 8, 2, 8]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=range(6))
    j = gp.Alias(m, "j", i)
    a = gp.Parameter(m, "a", domain=i, records=list(enumerate(V_WEIGHTS)))
    b = gp.Parameter(m, "b", domain=i, records=list(enumerate(W_WEIGHTS)))
    x = gp.Variable(m, "x", type="binary", domain=[i, j], description="v[i] = j and w[j] = i")
    row = gp.Equation(m, "row", domain=i)
    row[i] = gp.Sum(j, x[i, j]) == 1
    column = gp.Equation(m, "column", domain=i)
    column[j] = gp.Sum(i, x[i, j]) == 1
    objective = gp.Sum([i, j], (a[i] * j.val + b[j] * i.val) * x[i, j])
    model = gp.Model(m, "inverse", equations=[row, column], problem="MIP", sense="max", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

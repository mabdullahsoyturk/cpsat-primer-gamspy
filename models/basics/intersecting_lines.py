"""Two lines that meet in a fractional point (chapters/modelling.md, Linear Constraints).

The integer problem is infeasible, the relaxation has the solution x = y = 4/3.
"""

import gamspy as gp


def lines(kind):
    m = gp.Container()
    x = gp.Variable(m, "x", type=kind)
    y = gp.Variable(m, "y", type=kind)
    for variable in (x, y):
        variable.lo, variable.up = -100, 100
    line_1 = gp.Equation(m, "line_1")
    line_1[...] = x - y == 0
    line_2 = gp.Equation(m, "line_2")
    line_2[...] = 4 - x == 2 * y
    problem = "LP" if kind == "free" else "MIP"
    model = gp.Model(m, "lines", equations=[line_1, line_2], problem=problem, sense="feasibility")
    model.solve()
    return model.status, x.toValue()


def solve():
    status, _ = lines("integer")
    assert status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible), status
    status, x = lines("free")
    assert status == gp.ModelStatus.OptimalGlobal
    return {"integer": "INFEASIBLE", "relaxed_x": x}


if __name__ == "__main__":
    print(solve())

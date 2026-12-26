"""Product, modulo and division of integer variables (chapters/modelling.md, Multiplication, Division, and Modulo).

xyz = x y z, x = y mod 3 with the sign of y, and x = y / z truncated toward zero, for z different from 0. The quotients
become integer variables, which gives a model with bilinear terms. The snippet has no objective; xyz is maximized to
compare a value.
"""

import gamspy as gp

BOUND = 100


def solve():
    m = gp.Container()
    x = gp.Variable(m, "x", type="integer")
    y = gp.Variable(m, "y", type="integer")
    z = gp.Variable(m, "z", type="integer")
    third = gp.Variable(m, "third", type="integer", description="quotient of y and 3")
    rest = gp.Variable(m, "rest", type="integer", description="remainder of y / z")
    size = gp.Variable(m, "size", type="integer", description="|z|")
    product = gp.Variable(m, "product", description="y z")
    y_positive = gp.Variable(m, "y_positive", type="binary")
    z_positive = gp.Variable(m, "z_positive", type="binary")
    for variable, bound in ((x, 2), (y, BOUND), (z, BOUND), (third, 34), (rest, BOUND)):
        variable.lo, variable.up = -bound, bound
    size.lo, size.up = 1, BOUND
    product.lo, product.up = -(BOUND**2), BOUND**2

    rules = {
        "modulo": y == 3 * third + x,
        "division": y == x * z + rest,
        "multiply": product == y * z,
        # x, third and rest have the sign of y.
        "x_upper": x <= 2 * y_positive,
        "x_lower": x >= -2 * (1 - y_positive),
        "third_upper": third <= 34 * y_positive,
        "third_lower": third >= -34 * (1 - y_positive),
        "rest_upper": rest <= BOUND * y_positive,
        "rest_lower": rest >= -BOUND * (1 - y_positive),
        # size = |z| >= 1 and |rest| < |z|
        "size_1": size >= z,
        "size_2": size >= -z,
        "size_3": size <= z + 2 * BOUND * (1 - z_positive),
        "size_4": size <= -z + 2 * BOUND * z_positive,
        "small_1": rest <= size - 1,
        "small_2": -rest <= size - 1,
    }
    for name, rule in rules.items():
        gp.Equation(m, name)[...] = rule
    model = gp.Model(m, "arithmetic", equations=m.getEquations(), problem="MIQCP", sense="max", objective=x * product)
    model.solve(solver="scip", options=gp.Options(relative_optimality_gap=0))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
    assert abs(model.objective_value - model.objective_estimation) < 1
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())

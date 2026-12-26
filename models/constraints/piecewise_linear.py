"""Buy components and sell products with piecewise linear costs and gains (chapters/advanced_modelling.md).

Upstream uses the class PiecewiseLinearFunction of the package cpsat-utils. Here every function is a convex combination
of its break points with an SOS2 condition. Purchases and production are integer. Upstream also rounds the function
values to integers, which can lower the optimum a little; the default optimum has integer values.
"""

import gamspy as gp

NEEDS = {"product1": (3, 5, 2), "product2": (2, 1, 3)}
COMPONENTS = ["component1", "component2", "component3"]
POINTS = {
    "component1": [(0, 0), (1000, 400), (1500, 1300)],
    "component2": [(0, 0), (300, 300), (700, 500), (1200, 600), (1500, 1100)],
    "component3": [(0, 0), (200, 400), (500, 700), (1000, 900), (1500, 1500)],
    "product1": [(0, 0), (100, 800), (200, 1600), (300, 2000)],
    "product2": [(0, 0), (80, 1000), (150, 1300), (200, 1400), (300, 1500)],
}


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=list(POINTS), description="functions")
    c = gp.Set(m, "c", domain=f, records=COMPONENTS, description="components")
    p = gp.Set(m, "p", domain=f, records=list(NEEDS), description="products")
    b = gp.Set(m, "b", records=[f"point{k}" for k in range(5)], description="break points")
    points = [(name, f"point{k}", *xy) for name, row in POINTS.items() for k, xy in enumerate(row)]
    has = gp.Set(m, "has", domain=[f, b], records=[row[:2] for row in points])
    position = gp.Parameter(m, "position", domain=[f, b], records=[(name, k, x) for name, k, x, _ in points])
    height = gp.Parameter(m, "height", domain=[f, b], records=[(name, k, y) for name, k, _, y in points])
    needs = [(comp, prod, row[k]) for prod, row in NEEDS.items() for k, comp in enumerate(COMPONENTS)]
    need = gp.Parameter(m, "need", domain=[f, f], records=needs)

    amount = gp.Variable(m, "amount", type="integer", domain=f, description="bought or produced")
    amount.up[f] = gp.Smax(has[f, b], position[f, b])
    share = gp.Variable(m, "share", type="sos2", domain=[f, b], description="weight of a break point")
    share.fx[f, b].where[~has[f, b]] = 0
    one = gp.Equation(m, "one", domain=f)
    one[f] = gp.Sum(has[f, b], share[f, b]) == 1
    at = gp.Equation(m, "at", domain=f)
    at[f] = amount[f] == gp.Sum(has[f, b], position[f, b] * share[f, b])
    enough = gp.Equation(m, "enough", domain=f)
    enough[c] = gp.Sum(p, need[c, p] * amount[p]) <= amount[c]
    value = gp.Sum(has[p, b], height[p, b] * share[p, b]) - gp.Sum(has[c, b], height[c, b] * share[c, b])
    model = gp.Model(m, "piecewise", equations=[one, at, enough], problem="MIP", sense="max", objective=value)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "amount": {k: round(v) for k, v in amount.toDict().items()}}


if __name__ == "__main__":
    print(solve())

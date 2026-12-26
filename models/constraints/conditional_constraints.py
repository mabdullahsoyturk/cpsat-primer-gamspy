"""Choose a truck; its capacity and the driver's licence depend on the choice (chapters/modelling.md, Reification).

Upstream enforces `load <= capacity` only for the chosen truck. As exactly one truck is chosen, the conditional limits
are one linear constraint here. The snippet does not ask for a minimum load, so the model is solved for several.
"""

import gamspy as gp

COST = {"truck_a": 30, "truck_b": 40, "truck_c": 80}
CAPACITY = {"truck_a": 50, "truck_b": 80, "truck_c": 100}


def cheapest(minimum_load):
    m = gp.Container()
    t = gp.Set(m, "t", records=list(COST), description="trucks")
    lic = gp.Set(m, "lic", records=["big_truck", "special"], description="licences")
    cost = gp.Parameter(m, "cost", domain=t, records=list(COST.items()))
    capacity = gp.Parameter(m, "capacity", domain=t, records=list(CAPACITY.items()))
    use = gp.Variable(m, "use", type="binary", domain=t)
    licence = gp.Variable(m, "licence", type="binary", domain=lic)
    load = gp.Variable(m, "load_value", type="integer")
    load.lo, load.up = minimum_load, 100
    one = gp.Equation(m, "one")
    one[...] = gp.Sum(t, use[t]) == 1
    limit = gp.Equation(m, "limit")
    limit[...] = load <= gp.Sum(t, capacity[t] * use[t])
    allowed = gp.Equation(m, "allowed")
    allowed[...] = gp.Sum(lic, licence[lic]) >= use["truck_c"]
    model = gp.Model(
        m, "trucks", equations=[one, limit, allowed], problem="MIP", sense="min", objective=gp.Sum(t, cost[t] * use[t])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    return {f"load_{load}": cheapest(load) for load in (0, 60, 90)}


if __name__ == "__main__":
    print(solve())

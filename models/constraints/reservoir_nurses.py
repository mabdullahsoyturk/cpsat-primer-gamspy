"""Shifts of nurses so that the demand is covered with at most two extra nurses (examples/add_reservoir.ipynb).

Upstream uses a reservoir constraint on the number of nurses minus the demand, with integer start and end times. Here a
binary selects one possible shift per nurse. Upstream only looks for a feasible roster; here the number of nurses is
minimized to compare a value.
"""

import gamspy as gp

DEMAND_CHANGE = [3, 0, 0, 0, 2, 0, 0, 0, -1, 0, -1, 0, -3]
AVAILABLE = 2 * [(0, 7), (0, 4), (0, 8), (2, 9), (1, 5), (5, 12), (7, 12), (0, 12), (4, 12)]
MAX_SHIFT, MAX_EXTRA = 5, 2


def solve():
    shifts = [(b, e) for b in range(13) for e in range(b + 1, min(b + MAX_SHIFT, 12) + 1)]
    m = gp.Container()
    t = gp.Set(m, "t", records=range(len(DEMAND_CHANGE)), description="hours")
    n = gp.Set(m, "n", records=[f"nurse{k}" for k in range(len(AVAILABLE))], description="nurses")
    s = gp.Set(m, "s", records=[f"from{b}to{e}" for b, e in shifts], description="shifts")
    on = gp.Set(m, "on", domain=[s, t], records=[(f"from{b}to{e}", h) for b, e in shifts for h in range(b, e)])
    records = [
        (f"nurse{k}", f"from{b}to{e}") for k, (i, j) in enumerate(AVAILABLE) for b, e in shifts if i <= b and e <= j
    ]
    can = gp.Set(m, "can", domain=[n, s], records=records, description="nurse is available for the shift")
    demand = [sum(DEMAND_CHANGE[: h + 1]) for h in range(len(DEMAND_CHANGE))]
    demand = gp.Parameter(m, "demand", domain=t, records=list(enumerate(demand)))
    x = gp.Variable(m, "x", type="binary", domain=[n, s])
    one_shift = gp.Equation(m, "one_shift", domain=n)
    one_shift[n] = gp.Sum(can[n, s], x[n, s]) <= 1
    working = gp.Sum(gp.Domain(n, s).where[can[n, s] & on[s, t]], x[n, s])
    enough = gp.Equation(m, "enough", domain=t)
    enough[t] = working >= demand[t]
    not_too_many = gp.Equation(m, "not_too_many", domain=t)
    not_too_many[t] = working <= demand[t] + MAX_EXTRA
    model = gp.Model(
        m,
        "nurses",
        equations=[one_shift, enough, not_too_many],
        problem="MIP",
        sense="min",
        objective=gp.Sum(can[n, s], x[n, s]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

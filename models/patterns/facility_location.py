"""Uncapacitated facility location in two formulations (evaluations/flp/solve.py).

Upstream compares CP-SAT models that link clients and facilities per pair, summed up per facility, and with a
conditional constraint. The first two are linear and used here: they have the same optimum, but a different relaxation.
Upstream's instances are not part of its repository; this one is random (20 clients, 8 facilities, seed 0).
"""

from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "facility_location.csv"


def solve():
    with DATA.open() as file:
        opening, *allocation = [[int(v) for v in line.split(",")] for line in file]
    m = gp.Container()
    j = gp.Set(m, "j", records=[f"facility{k}" for k in range(len(opening))], description="facilities")
    i = gp.Set(m, "i", records=[f"client{k}" for k in range(len(allocation))], description="clients")
    open_cost = gp.Parameter(m, "open_cost", domain=j, records=[(f"facility{k}", v) for k, v in enumerate(opening)])
    records = [(f"client{a}", f"facility{b}", v) for a, row in enumerate(allocation) for b, v in enumerate(row)]
    cost = gp.Parameter(m, "cost", domain=[i, j], records=records)
    x = gp.Variable(m, "x", type="binary", domain=j, description="facility is open")
    y = gp.Variable(m, "y", type="binary", domain=[i, j], description="client is served by the facility")
    served = gp.Equation(m, "served", domain=i)
    served[i] = gp.Sum(j, y[i, j]) == 1
    per_pair = gp.Equation(m, "per_pair", domain=[i, j])
    per_pair[i, j] = y[i, j] <= x[j]
    per_facility = gp.Equation(m, "per_facility", domain=j)
    per_facility[j] = gp.Sum(i, y[i, j]) <= gp.Card(i) * x[j]
    total = gp.Sum(j, open_cost[j] * x[j]) + gp.Sum([i, j], cost[i, j] * y[i, j])
    result = {}
    for name, link in {"per_pair": per_pair, "per_facility": per_facility}.items():
        for problem in ("RMIP", "MIP"):
            model = gp.Model(
                m, f"{name}_{problem}", equations=[served, link], problem=problem, sense="min", objective=total
            )
            model.solve(options=gp.Options(relative_optimality_gap=0))
            assert model.status == gp.ModelStatus.OptimalGlobal
            result[f"{name}_relaxation" if problem == "RMIP" else name] = model.objective_value
    return result


if __name__ == "__main__":
    print(solve())

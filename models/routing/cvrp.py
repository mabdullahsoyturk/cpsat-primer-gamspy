"""Capacitated vehicle routing with and without a fleet limit (examples/cvrp).

Upstream compares three CP-SAT models. cvrp_mtz.py has load variables of Miller, Tucker and Zemlin on the arcs,
cvrp_multi_circuit.py uses a multi-circuit constraint instead of the degree constraints, and cvrp_circuit.py has one
circuit per vehicle. The first two have no limit on the vehicles, the third one has. Vehicles are identical, so the arcs
need no vehicle index here. The instance has 12 customers and was drawn with `generate_instance.py` and seed 0.
"""

import csv
import math
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "cvrp.csv"
CAPACITY = 12
VEHICLES = 3


def shortest(points, vehicles=None):
    size = len(points)
    distance = [
        (a, b, round(math.hypot(p[0] - q[0], p[1] - q[1])))
        for a, p in enumerate(points)
        for b, q in enumerate(points)
        if a != b
    ]
    m = gp.Container()
    n = gp.Set(m, "n", records=range(size), description="nodes, 0 is the depot")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    c = gp.Set(m, "c", domain=n, records=range(1, size), description="customers")
    d = gp.Parameter(m, "d", domain=[n, n], records=distance)
    demand = gp.Parameter(m, "demand", domain=n, records=[(k, q) for k, (_, _, q) in enumerate(points)])
    x = gp.Variable(m, "x", type="binary", domain=[n, n])
    x.fx[n, n] = 0
    load = gp.Variable(m, "load", type="positive", domain=n, description="load after the visit")
    load.lo[c], load.up[c] = demand[c], CAPACITY
    enter = gp.Equation(m, "enter", domain=n)
    enter[c] = gp.Sum(i, x[i, c]) == 1
    leave = gp.Equation(m, "leave", domain=n)
    leave[c] = gp.Sum(j, x[c, j]) == 1
    # Miller-Tucker-Zemlin, lifted with the arc in the other direction.
    add_load = gp.Equation(m, "add_load", domain=[n, n])
    between = gp.Set(m, "between", domain=[n, n], description="arcs between customers")
    between[i, j] = c[i] & c[j] & ~i.sameAs(j)
    add_load[between[i, j]] = (
        load[j] >= load[i] + demand[j] - CAPACITY * (1 - x[i, j]) + (CAPACITY - demand[i] - demand[j]) * x[j, i]
    )
    routes = gp.Sum(c, x["0", c])
    fleet = gp.Equation(m, "fleet", description="valid: enough vehicles for the total demand")
    fleet[...] = routes >= math.ceil(sum(q for _, _, q in points) / CAPACITY)
    equations = [enter, leave, add_load, fleet]
    if vehicles:
        limit = gp.Equation(m, "limit")
        limit[...] = routes <= vehicles
        equations.append(limit)
    length = gp.Sum([i, j], d[i, j] * x[i, j])
    model = gp.Model(m, "cvrp", equations=equations, problem="MIP", sense="min", objective=length)
    options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
    model.solve(solver="cplex", options=options)
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return round(model.objective_value)


def solve():
    with DATA.open() as file:
        points = [(int(row["x"]), int(row["y"]), int(row["demand"])) for row in csv.DictReader(file)]
    return {"any_fleet": shortest(points), "limited_fleet": shortest(points, vehicles=VEHICLES)}


if __name__ == "__main__":
    print(solve())

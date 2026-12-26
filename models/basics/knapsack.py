"""Introductory knapsack problem (chapters/intro.md)."""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "knapsack_intro.csv"
CAPACITY = 2000


def solve():
    with DATA.open() as file:
        rows = [(int(row["weight"]), int(row["value"])) for row in csv.DictReader(file)]
    m = gp.Container()
    i = gp.Set(m, "i", records=range(len(rows)), description="items")
    weight = gp.Parameter(m, "weight", domain=i, records=[(k, w) for k, (w, _) in enumerate(rows)])
    value = gp.Parameter(m, "value", domain=i, records=[(k, v) for k, (_, v) in enumerate(rows)])
    x = gp.Variable(m, "x", type="binary", domain=i, description="item is packed")
    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, weight[i] * x[i]) <= CAPACITY
    model = gp.Model(
        m, "knapsack", equations=[capacity], problem="MIP", sense="max", objective=gp.Sum(i, value[i] * x[i])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

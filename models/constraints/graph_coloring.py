"""Graph colouring with the smallest largest colour (examples/add_all_different.ipynb).

Upstream compares `x != y` per edge with all-different constraints on a graph of 35 connected caves with 35 nodes. Here
an edge excludes equal colours, colour by colour, and the graph has 8 caves with 8 nodes.
"""

import csv
from pathlib import Path

import gamspy as gp

DATA = Path(__file__).resolve().parents[2] / "data" / "caveman_edges.csv"


def solve():
    with DATA.open() as file:
        edges = [(int(row["v"]), int(row["w"])) for row in csv.DictReader(file)]
    nodes = sorted({node for edge in edges for node in edge})
    degree = {node: sum(node in edge for edge in edges) for node in nodes}
    m = gp.Container()
    v = gp.Set(m, "v", records=[f"v{k}" for k in nodes], description="nodes")
    w = gp.Alias(m, "w", v)
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(max(degree.values()))], description="colours from 0")
    edge = gp.Set(m, "edge", domain=[v, w], records=[(f"v{a}", f"v{b}") for a, b in edges])
    records = [(f"v{node}", f"c{k}") for node in nodes for k in range(degree[node])]
    possible = gp.Set(m, "possible", domain=[v, c], records=records, description="colour is below the degree")
    x = gp.Variable(m, "x", type="binary", domain=[v, c])
    used = gp.Variable(m, "used", type="binary", domain=c)
    one_color = gp.Equation(m, "one_color", domain=v)
    one_color[v] = gp.Sum(possible[v, c], x[v, c]) == 1
    differ = gp.Equation(m, "differ", domain=[v, w, c])
    differ[edge[v, w], c] = x[v, c].where[possible[v, c]] + x[w, c].where[possible[w, c]] <= used[c]
    in_order = gp.Equation(m, "in_order", domain=c)
    in_order[c].where[gp.Ord(c) > 1] = used[c] <= used[c.lag(1)]
    model = gp.Model(
        m, "coloring", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(c, used[c]) - 1
    )
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    return {"objective": round(model.objective_value)}


if __name__ == "__main__":
    print(solve())

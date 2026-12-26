"""Shortest path in a small directed graph (chapters/advanced_modelling.md, Creative usage of add_circuit).

Upstream closes the path to a circuit with an arc from the target to the source and lets the other nodes be skipped. A
path is one unit of flow, and the LP already has integral vertices.
"""

import gamspy as gp

GRAPH = {
    **{(0, 1): 13, (1, 0): 17, (1, 2): 16, (2, 1): 19, (0, 2): 22, (2, 0): 14},
    **{(3, 1): 28, (3, 2): 25, (0, 3): 30, (1, 3): 11, (2, 3): 27},
}
SOURCE, TARGET = "0", "3"


def solve():
    m = gp.Container()
    n = gp.Set(m, "n", records=range(4), description="nodes")
    i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
    arc = gp.Set(m, "arc", domain=[n, n], records=list(GRAPH))
    cost = gp.Parameter(m, "cost", domain=[n, n], records=[(*key, value) for key, value in GRAPH.items()])
    flow = gp.Variable(m, "flow", type="positive", domain=[n, n])
    balance = gp.Equation(m, "balance", domain=n)
    supply = gp.Number(1).where[n.sameAs(SOURCE)] - gp.Number(1).where[n.sameAs(TARGET)]
    balance[n] = gp.Sum(arc[n, j], flow[n, j]) - gp.Sum(arc[i, n], flow[i, n]) == supply
    objective = gp.Sum(arc[i, j], cost[i, j] * flow[i, j])
    model = gp.Model(m, "path", equations=[balance], problem="LP", sense="min", objective=objective)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    arcs = sorted([int(a), int(b)] for (a, b), level in flow.toDict().items() if level > 0.5)
    return {"objective": model.objective_value, "arcs": arcs}


if __name__ == "__main__":
    print(solve())

"""Round trip through as many nodes as possible within a budget (examples/add_circuit_budget.py).

Upstream draws 100 nodes without a seed, with a budget of 10 per node. The instance here has 40 nodes and was drawn with
the upstream function and seed 0.
"""

from pathlib import Path

import gamspy as gp
from _cycles import Cycles, read_costs

DATA = Path(__file__).resolve().parents[2] / "data" / "costs_budget.csv"
BUDGET_PER_NODE = 10


def solve():
    model = Cycles(read_costs(DATA), optional=True)
    budget = gp.Equation(model.m, "budget")
    budget[...] = model.length <= BUDGET_PER_NODE * len(model.nodes)
    model.equations.append(budget)
    visited, _ = model.solve("max", gp.Sum(model.n, model.visit[model.n]))
    return {"objective": visited}


if __name__ == "__main__":
    print(solve())

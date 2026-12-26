"""Travelling salesman problem with random arc costs (examples/add_circuit.py).

The solvers in examples/embedding_cpsat, examples/optimization_api and evaluations/tsp use the same model. Upstream
draws 150 nodes without a seed. The instance here has 60 nodes and was drawn with the upstream function and seed 0.
"""

from pathlib import Path

from _cycles import Cycles, read_costs

DATA = Path(__file__).resolve().parents[2] / "data" / "costs_tsp.csv"


def solve():
    model = Cycles(read_costs(DATA))
    cost, cycles = model.solve("min", model.length)
    return {"objective": cost, "n_nodes": len(cycles[0])}


if __name__ == "__main__":
    print(solve())

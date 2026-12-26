"""At most two round trips that visit all nodes (examples/add_circuit_multi_tour.py).

A circuit constraint also accepts an empty tour, so the two tours of upstream may be one. Upstream draws 100 nodes
without a seed. The instance here has 40 nodes and was drawn with the upstream function and seed 0.
"""

from pathlib import Path

from _cycles import Cycles, read_costs

DATA = Path(__file__).resolve().parents[2] / "data" / "costs_multi_tour.csv"
TOURS = 2


def solve():
    model = Cycles(read_costs(DATA), tours=TOURS)
    cost, cycles = model.solve("min", model.length)
    return {"objective": cost, "n_tours": len(cycles)}


if __name__ == "__main__":
    print(solve())

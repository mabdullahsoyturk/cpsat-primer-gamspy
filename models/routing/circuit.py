"""Shortest round trip in a small directed graph (chapters/advanced_modelling.md, add_circuit)."""

from _cycles import Cycles

GRAPH = {
    **{(0, 1): 13, (1, 0): 17, (1, 2): 16, (2, 1): 19, (0, 2): 22, (2, 0): 14},
    **{(3, 0): 15, (3, 1): 28, (3, 2): 25, (0, 3): 24, (1, 3): 11, (2, 3): 27},
}


def solve():
    model = Cycles(GRAPH)
    cost, cycles = model.solve("min", model.length)
    return {"objective": cost, "tour": cycles[0]}


if __name__ == "__main__":
    print(solve())

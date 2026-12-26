"""Pack 24 rectangles into a container of 40 by 15 (examples/add_no_overlap_2d.ipynb)."""

from _placements import pack

CONTAINER = (40, 15)
BOXES = [
    *((11, 3), (13, 3), (9, 2), (7, 2), (9, 3), (7, 3), (11, 2), (13, 2), (11, 4), (13, 4), (3, 5), (11, 2)),
    *((2, 2), (11, 3), (2, 3), (5, 4), (6, 4), (12, 2), (1, 2), (3, 5), (13, 5), (12, 4), (1, 4), (5, 2)),
]


def solve():
    return {"feasible": pack(CONTAINER, BOXES) == len(BOXES)}


if __name__ == "__main__":
    print(solve())

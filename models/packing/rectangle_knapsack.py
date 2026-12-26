"""Pack the most valuable rectangles, with and without rotation (evaluations/packing/solver).

The benchmark instances of upstream have up to 50 rectangles. The instance here holds the first twelve rectangles of
`instance_1.json` and a container of 15 by 12; the value of a rectangle is its width plus its height.
"""

from _placements import pack

CONTAINER = (15, 12)
BOXES = [(11, 3), (13, 3), (9, 2), (7, 2), (9, 3), (7, 3), (11, 2), (13, 2), (11, 4), (13, 4), (3, 5), (11, 2)]


def solve():
    values = [width + height for width, height in BOXES]
    # The example of chapters/advanced_modelling.md: two rectangles in a container of 10 by 10.
    chapter = pack((10, 10), [(2, 3), (4, 5)], rotate=True, values=[1, 1])
    return {
        "chapter": chapter,
        "without_rotation": pack(CONTAINER, BOXES, values=values),
        "with_rotation": pack(CONTAINER, BOXES, rotate=True, values=values),
    }


if __name__ == "__main__":
    print(solve())

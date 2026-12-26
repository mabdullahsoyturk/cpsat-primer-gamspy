"""Pack rectangles into a container on an integer grid.

CP-SAT uses a no-overlap constraint on two interval variables per rectangle. Here a binary selects the position of the
lower left corner of a rectangle (and its orientation), and every cell is covered at most once.
"""

import gamspy as gp


def pack(container, boxes, rotate=False, values=None):
    """Pack all boxes, or the most valuable ones if `values` is given. Returns the value or None if infeasible."""
    width, height = container
    shapes = [(k, 0, w, h) for k, (w, h) in enumerate(boxes)]
    if rotate:
        shapes += [(k, 1, h, w) for k, (w, h) in enumerate(boxes) if w != h]
    m = gp.Container()
    p = gp.Set(m, "p", records=range(max(width, height)), description="coordinates of cells")
    a, b, c, d = (gp.Alias(m, name, p) for name in "abcd")
    k = gp.Set(m, "k", records=[f"box{q}" for q in range(len(boxes))], description="rectangles")
    o = gp.Set(m, "o", records=["upright", "rotated"], description="orientation")
    names = o.toList()
    wide = gp.Parameter(m, "wide", domain=[k, o], records=[(f"box{q}", names[r], w) for q, r, w, _ in shapes])
    high = gp.Parameter(m, "high", domain=[k, o], records=[(f"box{q}", names[r], h) for q, r, _, h in shapes])
    fits = gp.Set(m, "fits", domain=[k, o, p, p], description="the rectangle stays inside the container")
    fits[k, o, a, b] = (wide[k, o] > 0) & (a.val + wide[k, o] <= width) & (b.val + high[k, o] <= height)
    x = gp.Variable(m, "x", type="binary", domain=[k, o, p, p], description="position of the lower left corner")
    packed = gp.Variable(m, "packed", type="binary", domain=k)
    if values is None:
        packed.fx[k] = 1
    place = gp.Equation(m, "place", domain=k)
    place[k] = gp.Sum(fits[k, o, a, b], x[k, o, a, b]) == packed[k]
    cell = gp.Equation(m, "cell", domain=[p, p])
    covers = fits[k, o, a, b] & (a.val <= c.val) & (a.val > c.val - wide[k, o])
    covers = covers & (b.val <= d.val) & (b.val > d.val - high[k, o])
    cell[c, d].where[(c.val < width) & (d.val < height)] = (
        gp.Sum(gp.Domain(k, o, a, b).where[covers], x[k, o, a, b]) <= 1
    )
    area = gp.Equation(m, "area", description="valid: the rectangles fit by area")
    box_area = gp.Parameter(m, "box_area", domain=k, records=[(f"box{q}", w * h) for q, (w, h) in enumerate(boxes)])
    area[...] = gp.Sum(k, box_area[k] * packed[k]) <= width * height
    value = gp.Parameter(
        m, "value", domain=k, records=[(f"box{q}", v) for q, v in enumerate(values or [1] * len(boxes))]
    )
    model = gp.Model(
        m,
        "packing",
        equations=[place, cell, area],
        problem="MIP",
        sense="max",
        objective=gp.Sum(k, value[k] * packed[k]),
    )
    model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4))
    if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
        return None
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
    return round(model.objective_value)

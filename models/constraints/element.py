"""Value of an array at a variable index (chapters/modelling.md, Element/Array Constraints).

CP-SAT has the constraint value = array[index]. Here a binary per position links the value to the entry. The snippet has
no objective; 2 value - (x + y + z) + index is maximized to compare a value.
"""

import gamspy as gp

BOUND = 100


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=["x", "y", "z"], description="positions of the array")
    entry = gp.Variable(m, "entry", type="integer", domain=p)
    entry.lo[p], entry.up[p] = -BOUND, BOUND
    value = gp.Variable(m, "value")
    at = gp.Variable(m, "at", type="binary", domain=p, description="the index is p")
    one_index = gp.Equation(m, "one_index")
    one_index[...] = gp.Sum(p, at[p]) == 1
    upper = gp.Equation(m, "upper", domain=p)
    upper[p] = value <= entry[p] + 2 * BOUND * (1 - at[p])
    lower = gp.Equation(m, "lower", domain=p)
    lower[p] = value >= entry[p] - 2 * BOUND * (1 - at[p])
    index = gp.Sum(p, (gp.Ord(p) - 1) * at[p])
    model = gp.Model(
        m,
        "element",
        equations=m.getEquations(),
        problem="MIP",
        sense="max",
        objective=2 * value - gp.Sum(p, entry[p]) + index,
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "index": round(at.toDense().argmax())}


if __name__ == "__main__":
    print(solve())

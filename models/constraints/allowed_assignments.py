"""Allowed and forbidden combinations of employees (chapters/modelling.md, Domains and Combinations).

An allowed table becomes a choice of one row. A forbidden row is excluded by one constraint. The model lists all
combinations. An employee has one binary for "works" and one for "is off", so that every combination has four ones.
"""

import gamspy as gp
from _enumerate import enumerate_solutions

TABLE = [[1, 0, 1, 0], [0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 0, 1]]


def combinations(allowed):
    m = gp.Container()
    e = gp.Set(m, "e", records=[f"employee_{k}" for k in range(1, 5)], description="employees")
    v = gp.Set(m, "v", records=["0", "1"], description="value of the employee's variable")
    r = gp.Set(m, "r", records=[f"row{k}" for k in range(len(TABLE))], description="rows of the table")
    records = [
        (f"row{k}", f"employee_{c}", str(entry)) for k, row in enumerate(TABLE) for c, entry in enumerate(row, 1)
    ]
    table = gp.Set(m, "row_entry", domain=[r, e, v], records=records)
    x = gp.Variable(m, "x", type="binary", domain=[e, v])
    one_value = gp.Equation(m, "one_value", domain=e)
    one_value[e] = gp.Sum(v, x[e, v]) == 1
    if allowed:
        chosen = gp.Variable(m, "chosen", type="binary", domain=r)
        one_row = gp.Equation(m, "one_row")
        one_row[...] = gp.Sum(r, chosen[r]) == 1
        match = gp.Equation(m, "match", domain=[e, v])
        match[e, v] = x[e, v] == gp.Sum(table[r, e, v], chosen[r])
        equations = [one_value, one_row, match]
    else:
        forbid = gp.Equation(m, "forbid", domain=r)
        forbid[r] = gp.Sum(table[r, e, v], x[e, v]) <= len(TABLE[0]) - 1
        equations = [one_value, forbid]
    solutions = [dict(keys) for keys in enumerate_solutions(m, x, equations)]
    return sorted([int(solution[name]) for name in e.toList()] for solution in solutions)


def solve():
    return {"allowed": combinations(allowed=True), "forbidden": combinations(allowed=False)}


if __name__ == "__main__":
    print(solve())

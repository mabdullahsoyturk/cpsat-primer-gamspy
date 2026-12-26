"""Nurse rostering with preferences and contractors (examples/tdd/nurserostering, chapters/test_driven_optimization.md).

The instance is `test_fixed_instance` of upstream: 8 nurses and 21 shifts of 8 hours in one week that starts on a
Wednesday. Upstream forbids the shifts that are too close to a chosen shift; as the shifts have equal lengths, this is
one constraint per nurse and window of shifts here.
"""

import math

import gamspy as gp

DAYS, SHIFT_HOURS, STAFF_WEIGHT = 7, 8, 2
MORNING, DAY, NIGHT = range(3)
WEEKEND, SUNDAY = [3, 4], 4  # day numbers, day 0 is a Wednesday
SHIFTS = [(day, part) for day in range(DAYS) for part in range(3)]
# name: (preferred shifts, weight of a preference, blocked shifts, staff, hours of rest)
NURSES = {
    "alice": (lambda d, p: p == MORNING, 3, lambda d, p: d == SUNDAY, True, 10),
    "bob": (lambda d, p: p == NIGHT, 3, lambda d, p: False, True, 10),
    "clara": (lambda d, p: d in WEEKEND, 2, lambda d, p: d not in WEEKEND, True, 10),
    "dan": (lambda d, p: False, 1, lambda d, p: False, True, 8),
    "eve": (lambda d, p: p == DAY, 2, lambda d, p: False, False, 10),
    "frank": (lambda d, p: p == DAY, 2, lambda d, p: False, True, 10),
    "grace": (lambda d, p: p == MORNING, 3, lambda d, p: False, True, 10),
    "heidi": (lambda d, p: False, 1, lambda d, p: False, False, 8),
}


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=[f"day{d}_{p}" for d, p in SHIFTS], description="shifts in order of time")
    s2 = gp.Alias(m, "s2", s)
    n = gp.Set(m, "n", records=list(NURSES), description="nurses")
    demand = gp.Parameter(m, "demand", domain=s, records=[(f"day{d}_{p}", 2 if p == DAY else 1) for d, p in SHIFTS])
    preferred, blocked, cost = [], [], []
    for name, (likes, weight, blocks, staff, _) in NURSES.items():
        preferred += [(name, f"day{d}_{p}", weight) for d, p in SHIFTS if likes(d, p)]
        blocked += [(name, f"day{d}_{p}") for d, p in SHIFTS if blocks(d, p)]
        cost += [] if staff else [(name, STAFF_WEIGHT)]
    preference = gp.Parameter(m, "preference", domain=[n, s], records=preferred)
    blocked = gp.Set(m, "blocked", domain=[n, s], records=blocked)
    contractor = gp.Parameter(m, "contractor", domain=n, records=cost, description="cost per shift of a contractor")
    # The rest covers this many of the following shifts.
    rest = [(name, math.ceil(row[4] / SHIFT_HOURS)) for name, row in NURSES.items()]
    rest = gp.Parameter(m, "rest", domain=n, records=rest)

    x = gp.Variable(m, "x", type="binary", domain=[n, s])
    x.fx[blocked[n, s]] = 0
    covered = gp.Equation(m, "covered", domain=s)
    covered[s] = gp.Sum(n, x[n, s]) >= demand[s]
    rested = gp.Equation(m, "rested", domain=[n, s])
    window = (gp.Ord(s2) >= gp.Ord(s)) & (gp.Ord(s2) <= gp.Ord(s) + rest[n])
    rested[n, s] = gp.Sum(s2.where[window], x[n, s2]) <= 1
    objective = gp.Sum([n, s], (contractor[n] - preference[n, s]) * x[n, s])
    model = gp.Model(m, "roster", equations=[covered, rested], problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

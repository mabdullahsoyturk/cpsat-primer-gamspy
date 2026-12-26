"""Assign start times and rooms to meetings without overlaps, in slots of five minutes.

CP-SAT uses interval variables and no-overlap constraints per room. Here a binary selects the start slot and the room,
and every room holds at most one meeting per slot.
"""

import gamspy as gp


def slot(hour, minute=0):
    """Slots of five minutes since 8:00."""
    return (hour - 8) * 12 + minute // 5


def clock(index):
    return f"{8 + index // 12}:{index % 12 * 5:02d}"


def schedule(meetings, rooms):
    """`meetings` maps names to (list of (first, last) start slots, duration). Minimizes the sum of the start slots."""
    starts = {
        name: [k for first, last in ranges for k in range(first, last + 1)] for name, (ranges, _) in meetings.items()
    }
    horizon = max(starts[name][-1] + duration for name, (_, duration) in meetings.items())
    m = gp.Container()
    t = gp.Set(m, "t", records=range(horizon), description="slots")
    s = gp.Alias(m, "s", t)
    k = gp.Set(m, "k", records=list(meetings), description="meetings")
    r = gp.Set(m, "r", records=rooms, description="rooms")
    can = gp.Set(m, "can", domain=[k, t], records=[(name, v) for name, row in starts.items() for v in row])
    duration = gp.Parameter(m, "duration", domain=k, records=[(name, d) for name, (_, d) in meetings.items()])
    x = gp.Variable(m, "x", type="binary", domain=[k, r, t], description="meeting starts in room r at slot t")
    once = gp.Equation(m, "once", domain=k)
    once[k] = gp.Sum(gp.Domain(r, t).where[can[k, t]], x[k, r, t]) == 1
    one_at_a_time = gp.Equation(m, "one_at_a_time", domain=[r, t])
    running = can[k, s] & (s.val <= t.val) & (s.val > t.val - duration[k])
    one_at_a_time[r, t] = gp.Sum(gp.Domain(k, s).where[running], x[k, r, s]) <= 1
    objective = gp.Sum(gp.Domain(k, r, t).where[can[k, t]], t.val * x[k, r, t])
    model = gp.Model(m, "meetings", equations=[once, one_at_a_time], problem="MIP", sense="min", objective=objective)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    chosen = {name: (int(start), room) for (name, room, start), level in x.toDict().items() if level > 0.5}
    return round(model.objective_value), chosen

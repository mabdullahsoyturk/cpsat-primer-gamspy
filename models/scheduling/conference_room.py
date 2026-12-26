"""Four meetings in one conference room (examples/add_no_overlap_scheduling.py).

Upstream looks for any schedule. The sum of the start times is minimized here to compare a value.
"""

from _meetings import clock, schedule, slot

MEETINGS = {
    "meeting_a": ([(slot(8), slot(12)), (slot(16), slot(17))], 24),
    "meeting_b": ([(slot(10), slot(12))], 6),
    "meeting_c": ([(slot(16), slot(17))], 3),
    "meeting_d": ([(slot(8), slot(10)), (slot(12), slot(14))], 12),
}


def solve():
    objective, chosen = schedule(MEETINGS, ["room"])
    return {"objective": objective, "start": {name: clock(start) for name, (start, _) in chosen.items()}}


if __name__ == "__main__":
    print(solve())

"""Seven meetings in two conference rooms (chapters/advanced_modelling.md, Scheduling for Multiple Resources).

Upstream uses optional intervals, one per meeting and room, and looks for any schedule. The sum of the start times is
minimized here to compare a value.
"""

from _meetings import clock, schedule, slot

MEETINGS = {
    "meeting_a": ([(slot(8), slot(12)), (slot(16), slot(16))], 24),
    "meeting_b": ([(slot(10), slot(12))], 48),
    "meeting_c": ([(slot(16), slot(17))], 6),
    "meeting_d": ([(slot(8), slot(10)), (slot(12), slot(14))], 12),
    "meeting_e": ([(slot(10), slot(12))], 24),
    "meeting_f": ([(slot(14), slot(14))], 48),
    "meeting_g": ([(slot(14), slot(16))], 24),
}


def solve():
    objective, chosen = schedule(MEETINGS, ["room_a", "room_b"])
    return {"objective": objective, "start": {name: clock(start) for name, (start, _) in chosen.items()}}


if __name__ == "__main__":
    print(solve())

"""All words of length four that an automaton accepts (chapters/advanced_modelling.md, Automaton Constraints).

The run of the automaton is a path of one unit of flow through a network with one copy of the states per position.
"""

import gamspy as gp
from _enumerate import enumerate_solutions

LENGTH, START, FINAL = 4, 0, [3]
TRANSITIONS = [(0, 0, 1), (1, 0, 1), (1, 1, 2), (2, 0, 0), (2, 1, 1), (2, 2, 3), (3, 0, 3)]  # state, letter, next


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=[f"p{k}" for k in range(LENGTH)], description="positions")
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(4)], description="states")
    a = gp.Set(m, "a", records=[f"a{k}" for k in range(3)], description="letters")
    n = gp.Alias(m, "n", s)
    move = gp.Set(m, "move", domain=[s, a, n], records=[(f"s{q}", f"a{c}", f"s{r}") for q, c, r in TRANSITIONS])
    final = gp.Set(m, "final", domain=s, records=[f"s{k}" for k in FINAL])
    flow = gp.Variable(m, "flow", type="binary", domain=[p, s, a, n])
    letter = gp.Variable(m, "letter", type="binary", domain=[p, a])

    start = gp.Equation(m, "start")
    start[...] = gp.Sum(move[f"s{START}", a, n], flow["p0", f"s{START}", a, n]) == 1
    one_move = gp.Equation(m, "one_move", domain=p)
    one_move[p] = gp.Sum(move[s, a, n], flow[p, s, a, n]) == 1
    keep = gp.Equation(m, "keep", domain=[p, s])
    keep[p, n].where[gp.Ord(p) > 1] = gp.Sum(move[s, a, n], flow[p.lag(1), s, a, n]) == gp.Sum(
        move[n, a, s], flow[p, n, a, s]
    )
    accept = gp.Equation(m, "accept")
    accept[...] = gp.Sum(move[s, a, final[n]], flow[f"p{LENGTH - 1}", s, a, n]) == 1
    read = gp.Equation(m, "read", domain=[p, a])
    read[p, a] = letter[p, a] == gp.Sum(move[s, a, n], flow[p, s, a, n])
    solutions = enumerate_solutions(m, letter, [start, one_move, keep, accept, read])
    return {"words": sorted([int(name[1:]) for _, name in sorted(keys)] for keys in solutions)}


if __name__ == "__main__":
    print(solve())

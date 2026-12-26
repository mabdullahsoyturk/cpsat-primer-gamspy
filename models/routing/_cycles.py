"""Directed cycles through nodes: assignment model with cycle cuts that are added when violated.

CP-SAT has one circuit constraint per tour, with a loop for every node that is skipped. Here x[i, j] is an arc of some
tour and visit[i] says that a tour contains i. If the solution has more than `tours` cycles, take one node from each of
`tours` + 1 of them: if all these nodes are visited, some arc must leave one of the cycles.
"""

import gamspy as gp


class Cycles:
    def __init__(self, cost, tours=1, optional=False, max_cuts=3000):
        """`cost` maps arcs (i, j) to their cost."""
        self.tours, self.cuts = tours, []
        self.nodes = sorted({node for arc in cost for node in arc})
        self.m = m = gp.Container()
        self.n = n = gp.Set(m, "n", records=self.nodes, description="nodes")
        self.i, self.j = i, j = gp.Alias(m, "i", n), gp.Alias(m, "j", n)
        self.arc = arc = gp.Set(m, "arc", domain=[n, n], records=list(cost))
        self.cost = gp.Parameter(m, "cost", domain=[n, n], records=[(*key, value) for key, value in cost.items()])
        self.x = x = gp.Variable(m, "x", type="binary", domain=[n, n], description="arc is used")
        self.visit = visit = gp.Variable(m, "visit", type="binary", domain=n)
        if not optional:
            visit.fx[n] = 1
        enter = gp.Equation(m, "enter", domain=n)
        enter[n] = gp.Sum(arc[i, n], x[i, n]) == visit[n]
        leave = gp.Equation(m, "leave", domain=n)
        leave[n] = gp.Sum(arc[n, j], x[n, j]) == visit[n]
        no_pairs = gp.Equation(m, "no_pairs", domain=[n, n], description="valid: no cycles of two nodes")
        no_pairs[arc[i, j]].where[(gp.Ord(i) < gp.Ord(j)) & arc[j, i]] = x[i, j] + x[j, i] <= visit[i]
        self.equations = [enter, leave] + ([no_pairs] if tours == 1 and len(self.nodes) > 2 and not optional else [])

        self.k = k = gp.Set(m, "k", records=[f"cut{q}" for q in range(max_cuts)], description="cycle cuts")
        self.g = g = gp.Set(m, "g", records=[f"cycle{q}" for q in range(tours + 1)], description="cycles of a cut")
        self.member = member = gp.Set(m, "member", domain=[k, g, n], description="nodes of the cycles")
        self.witness = witness = gp.Set(m, "witness", domain=[k, n], description="one node of each cycle")
        self.active = active = gp.Set(m, "active", domain=k)
        self.cut = gp.Equation(m, "cut", domain=k)
        leaving = gp.Sum(gp.Domain(g, i, j).where[arc[i, j] & member[k, g, i] & ~member[k, g, j]], x[i, j])
        self.cut[active[k]] = leaving >= gp.Sum(witness[k, n], visit[n]) - tours
        self.length = gp.Sum(arc[i, j], self.cost[i, j] * x[i, j])

    def add_cuts(self, cycles):
        cycles = sorted(cycles, key=len)
        size = self.tours + 1
        for first in range(len(cycles) - size + 1):
            chosen = cycles[first : first + size]
            self.cuts.append(([chosen[0]] if size == 2 else chosen, [cycle[0] for cycle in chosen]))
        names = [(f"cut{k}", groups, nodes) for k, (groups, nodes) in enumerate(self.cuts)]
        self.member.setRecords(
            [(k, f"cycle{q}", v) for k, groups, _ in names for q, nodes in enumerate(groups) for v in nodes]
        )
        self.witness.setRecords([(k, v) for k, _, nodes in names for v in nodes])
        self.active.setRecords([k for k, _, _ in names])

    def solve(self, sense, objective):
        while True:
            equations = [*self.equations, *([self.cut] if self.cuts else [])]
            model = gp.Model(self.m, "cycles", equations=equations, problem="MIP", sense=sense, objective=objective)
            options = gp.Options(relative_optimality_gap=0, absolute_optimality_gap=0.99, threads=4)
            model.solve(solver="cplex", options=options)
            assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
            cycles = self.cycles()
            if len(cycles) <= self.tours:
                return round(model.objective_value), cycles
            self.add_cuts(cycles)

    def cycles(self):
        """Node sequences of the cycles in the current solution."""
        following = {int(a): int(b) for (a, b), level in self.x.toDict().items() if level > 0.5}
        cycles = []
        while following:
            node = min(following)
            cycle = []
            while node in following:
                cycle.append(node)
                node = following.pop(node)
            cycles.append(cycle)
        return cycles


def read_costs(path):
    """Cost matrix without header; the diagonal is not an arc."""
    with path.open() as file:
        rows = [[int(v) for v in line.split(",")] for line in file]
    return {(a, b): v for a, row in enumerate(rows) for b, v in enumerate(row) if a != b}

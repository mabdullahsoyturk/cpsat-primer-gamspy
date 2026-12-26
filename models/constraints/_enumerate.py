"""Enumerate all solutions of a model with binary variables by excluding the ones that were found."""

import gamspy as gp


def enumerate_solutions(m, x, equations, max_solutions=1000):
    """All 0-1 matrices x[i, j] that satisfy the equations and have the same number of ones."""
    i, j = x.domain
    f = gp.Set(m, "f", records=[f"found{k}" for k in range(max_solutions)], description="solutions found so far")
    found = gp.Set(m, "found", domain=[f, i, j])
    ones = gp.Parameter(m, "ones", domain=f, description="number of ones of the solution")
    exclude = gp.Equation(m, "exclude", domain=f)
    exclude[f].where[ones[f] > 0] = gp.Sum(found[f, i, j], x[i, j]) <= ones[f] - 1
    solutions = []
    while True:
        cuts = [exclude] if solutions else []
        model = gp.Model(m, "enumerate", equations=[*equations, *cuts], problem="MIP", sense="feasibility")
        model.solve()
        if model.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.IntegerInfeasible):
            return solutions
        assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer), model.status
        chosen = [key for key, level in x.toDict().items() if level > 0.5]
        solutions.append(chosen)
        found.setRecords([(f"found{k}", *key) for k, keys in enumerate(solutions) for key in keys])
        ones.setRecords([(f"found{k}", len(keys)) for k, keys in enumerate(solutions)])

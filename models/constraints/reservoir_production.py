"""Least production of machine A when the stock may not become negative (chapters/advanced_modelling.md, Reservoir).

Two machines produce 100 kg together, the third one consumes 30 kg between them. All event times are fixed, so the
reservoir constraint is one stock balance per event.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=["a_produces", "consumption", "b_produces"], description="events in order")
    a = gp.Variable(m, "a", type="integer", description="kg produced by machine A")
    a.up = 100
    stock = gp.Variable(m, "stock", type="positive", domain=t)
    stock.up[t] = 100
    balance = gp.Equation(m, "balance", domain=t)
    balance[t] = (
        stock[t] == stock[t.lag(1)] + a.where[t.first] - gp.Number(30).where[gp.Ord(t) == 2] + (100 - a).where[t.last]
    )
    model = gp.Model(m, "reservoir", equations=[balance], problem="MIP", sense="min", objective=1 * a)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())

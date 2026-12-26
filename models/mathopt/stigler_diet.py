"""Simplified Stigler diet (chapters/mathopt.md)."""

import gamspy as gp

FOODS = {  # cost, calories, protein, calcium
    "wheat_flour": (0.36, 364.0, 10.0, 15.0),
    "milk": (0.23, 150.0, 8.0, 285.0),
    "cabbage": (0.10, 25.0, 1.3, 40.0),
    "beef": (1.20, 250.0, 26.0, 20.0),
}
REQUIRED = {"calories": 2000.0, "protein": 55.0, "calcium": 800.0}
MAX_SERVINGS = 20


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=list(FOODS), description="foods")
    n = gp.Set(m, "n", records=list(REQUIRED), description="nutrients")
    cost = gp.Parameter(m, "cost", domain=f, records=[(food, row[0]) for food, row in FOODS.items()])
    records = [(food, name, v) for food, row in FOODS.items() for name, v in zip(REQUIRED, row[1:])]
    content = gp.Parameter(m, "content", domain=[f, n], records=records)
    required = gp.Parameter(m, "required", domain=n, records=list(REQUIRED.items()))
    servings = gp.Variable(m, "servings", type="positive", domain=f)
    servings.up[f] = MAX_SERVINGS
    enough = gp.Equation(m, "enough", domain=n)
    enough[n] = gp.Sum(f, content[f, n] * servings[f]) >= required[n]
    objective = gp.Sum(f, cost[f] * servings[f])
    model = gp.Model(m, "diet", equations=[enough], problem="LP", sense="min", objective=objective)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "servings": {food: servings.toDict()[food] for food in FOODS}}


if __name__ == "__main__":
    print(solve())

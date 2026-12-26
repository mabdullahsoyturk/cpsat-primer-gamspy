"""Run the CP-SAT code of the primer and write its proven results to oracle/expected.json.

    python oracle/run_reference.py <checkout of d-krupke/cpsat-primer> [substring of a model path ...]

The snippets of the chapters, the scripts and the notebook cells are executed from the checkout, with the data that the
GAMSPy models use. Most snippets only build a model; `best` then adds the objective that is named in the docstring of
the GAMSPy model. Every recorded value is proven optimal.
"""

import csv
import importlib
import itertools
import json
import math
import re
import sys
import types
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
UPSTREAM = Path(sys.argv[1]).resolve()
sys.path[:0] = [
    str(UPSTREAM / part) for part in ("tests", "examples", "examples/tdd", "evaluations/flp", "evaluations")
]
CASES = {}


def case(model, source, kind="executed", **options):
    def register(function):
        CASES[model] = (function, source, kind, options)
        return function

    return register


# Every solve of upstream code runs without a gap and with four workers.
original_solve = cp_model.CpSolver.solve


def exact_solve(self, model, callback=None):
    self.parameters.num_workers = 4
    self.parameters.relative_gap_limit = 0
    self.parameters.max_time_in_seconds = 900
    self.parameters.log_search_progress = False
    status = original_solve(self, model, callback)
    assert status in (cp_model.OPTIMAL, cp_model.INFEASIBLE), self.status_name(status)
    return status


cp_model.CpSolver.solve = cp_model.CpSolver.Solve = exact_solve


def snippet(name, **predefined):
    """Namespace of a marked snippet of the chapters, run with the helper of upstream's tests."""
    return importlib.import_module("_snippets").run_snippet(name, **predefined)


def block(chapter, marker, replace=None, **names):
    """Run the python block of a chapter that contains the marker."""
    text = (UPSTREAM / "chapters" / f"{chapter}.md").read_text()
    code = next(b for b in re.findall(r"```python\n(.*?)```", text, flags=re.S) if marker in b)
    return execute(code, replace, names)


def cells(notebook, *markers, **names):
    """Run the cells of a notebook that contain one of the markers."""
    content = json.loads((UPSTREAM / "examples" / f"{notebook}.ipynb").read_text())["cells"]
    sources = ["".join(cell["source"]) for cell in content if cell["cell_type"] == "code"]
    code = "\n".join(source for source in sources if any(marker in source for marker in markers))
    return execute(code, None, names)


def script(name, replace=None, **names):
    return execute((UPSTREAM / name).read_text(), replace, {"__name__": "__main__", **names})


def execute(code, replace, names):
    for old, new in (replace or {}).items():
        assert old in code, old
        code = code.replace(old, new)
    module = types.ModuleType("upstream")
    module.__dict__.update({"cp_model": cp_model, **names})
    sys.modules["upstream"] = module
    exec(compile(code, "upstream", "exec"), module.__dict__)
    return module.__dict__


def best(model, sense, objective):
    getattr(model, sense)(objective)
    solver = cp_model.CpSolver()
    assert solver.solve(model) == cp_model.OPTIMAL
    return solver


def all_solutions(model, variables):
    class Collector(cp_model.CpSolverSolutionCallback):
        def on_solution_callback(self):
            found.append([self.value(v) for v in variables])

    found = []
    solver = cp_model.CpSolver()
    solver.parameters.enumerate_all_solutions = True
    solver.parameters.num_workers = 1
    assert original_solve(solver, model, Collector()) == cp_model.OPTIMAL
    return sorted(found)


def rows(name):
    with (DATA / name).open() as file:
        return [{key: int(value) for key, value in row.items()} for row in csv.DictReader(file)]


def matrix(name):
    return [[int(v) for v in line.split(",")] for line in (DATA / name).read_text().split()]


# basics -------------------------------------------------------------------------------------------------------------
@case("basics/first_model.py", "chapters/example.md")
def _():
    run = snippet("example/first_model")
    solver = run["solver"]
    return {"objective": solver.objective_value, "x": solver.value(run["x"]), "y": solver.value(run["y"])}


@case("basics/knapsack.py", "chapters/intro.md")
def _():
    return {"objective": block("intro", "accumulated_weight")["solver"].objective_value}


@case("basics/negated_literals.py", "chapters/modelling.md")
def _():
    run = block("modelling", "i * ~x_vars[i]")
    solver = cp_model.CpSolver()
    solver.solve(run["model"])
    return {"objective": solver.objective_value, "x": [solver.value(x) for x in run["x_vars"][1:]]}


@case("basics/lexicographic_objectives.py", "chapters/modelling.md")
def _():
    run = block("modelling", "second_objective")
    solver = run["solver"]
    return {
        "first_objective": solver.value(run["first_objective"]),
        "second_objective": solver.value(run["second_objective"]),
    }


@case("basics/intersecting_lines.py", "chapters/modelling.md", note="The relaxed point is given in the text.")
def _():
    run = block("modelling", "model.add(4 - x == 2 * y)")
    return {"integer": run["solver"].status_name(run["status"]), "relaxed_x": 4 / 3}


# constraints --------------------------------------------------------------------------------------------------------
@case("constraints/conditional_constraints.py", "chapters/modelling.md")
def _():
    out = {}
    for load in (0, 60, 90):
        run = block("modelling", "driver_has_special_license", model=cp_model.CpModel())
        run["model"].add(run["load_value"] >= load)
        solver = cp_model.CpSolver()
        assert solver.solve(run["model"]) == cp_model.OPTIMAL
        out[f"load_{load}"] = solver.objective_value
    return out


@case("constraints/abs_min_max.py", "chapters/modelling.md", note="objective added on both sides")
def _():
    run = block("modelling", "add_min_equality")
    solver = best(run["model"], "maximize", run["abs_xz"] + run["min_xyz"] - 2 * run["max_xyz"])
    return {"objective": solver.objective_value}


@case("constraints/arithmetic.py", "chapters/modelling.md", note="objective added on both sides")
def _():
    run = block("modelling", "add_modulo_equality")
    return {"objective": best(run["model"], "maximize", run["xyz"]).objective_value}


@case("constraints/all_different.py", "chapters/modelling.md", note="objectives added on both sides")
def _():
    run = block("modelling", "add_all_different([x, y, z])")
    model, variables = run["model"], run["vars"]
    weights = [k % 3 - 1 for k in range(10)]
    # The first loop variable of the snippet shadows x, so the first three variables are taken by their position.
    xyz = sum(model.get_int_var_from_proto_index(k) for k in range(3))
    offsets = sum(w * v for w, v in zip(weights, variables))
    return {
        "xyz": best(model, "maximize", xyz).objective_value,
        "with_offsets": best(model, "maximize", offsets).objective_value,
    }


@case("constraints/graph_coloring.py", "examples/add_all_different.ipynb", note="8 caves with 8 nodes instead of 35")
def _():
    import networkx as nx

    run = cells("add_all_different", "def solve_coloring")
    graph = nx.Graph([(row["v"], row["w"]) for row in rows("caveman_edges.csv")])
    graph = nx.relabel_nodes(graph, {node: node for node in graph})
    ordered = nx.Graph()
    ordered.add_nodes_from(sorted(graph))
    ordered.add_edges_from(graph.edges())
    captured = {}
    solver_class = cp_model.CpSolver

    class Recording(solver_class):
        def solve(self, model, callback=None):
            status = exact_solve(self, model, callback)
            captured["objective"] = self.objective_value
            return status

    run["cp_model"].CpSolver = Recording
    try:
        assert run["solve_coloring"](ordered, use_all_different=False) == cp_model.OPTIMAL
    finally:
        cp_model.CpSolver = solver_class
    return captured


@case("constraints/allowed_assignments.py", "chapters/modelling.md")
def _():
    names = [f"x_employee_{k}" for k in range(1, 5)]
    allowed = block("modelling", "add_allowed_assignments(\n    [x_employee_1, x")
    fresh = cp_model.CpModel()
    variables = {name: fresh.new_bool_var(name) for name in names}
    block("modelling", "prohibit_assignments", model=fresh, **variables)
    return {
        "allowed": all_solutions(allowed["model"], [allowed[name] for name in names]),
        "forbidden": all_solutions(fresh, list(variables.values())),
    }


@case("constraints/expression_domain.py", "chapters/modelling.md", note="objective added on both sides")
def _():
    run = block("modelling", "add_linear_expression_in_domain")
    return {"objective": best(run["model"], "maximize", 3 * run["x"] + run["y"]).objective_value}


@case("constraints/element.py", "chapters/modelling.md", note="objective added on both sides")
def _():
    run = block("modelling", "add_element")
    value = 2 * run["value_at_index_var"] - sum(run["var_array"]) + run["index_var"]
    solver = best(run["model"], "maximize", value)
    return {"objective": solver.objective_value, "index": solver.value(run["index_var"])}


@case("constraints/inverse.py", "chapters/modelling.md", note="objective added on both sides")
def _():
    run = block("modelling", "add_inverse")
    weights = [3, 1, 4, 1, 5, 9, 2, 7, 1, 8, 2, 8]
    objective = sum(a * v for a, v in zip(weights, [*run["v"], *run["w"]]))
    return {"objective": best(run["model"], "maximize", objective).objective_value}


@case("constraints/automaton.py", "chapters/advanced_modelling.md")
def _():
    run = block("advanced_modelling", "add_automaton")
    return {"words": all_solutions(run["model"], run["transition_variables"])}


@case("constraints/reservoir_production.py", "chapters/advanced_modelling.md")
def _():
    run = block("advanced_modelling", "kg produced by machine A")
    solver = cp_model.CpSolver()
    solver.solve(run["model"])
    return {"objective": solver.objective_value}


@case(
    "constraints/reservoir_nurses.py",
    "examples/add_reservoir.ipynb, chapters/advanced_modelling.md",
    kind="derived",
    note="objective added on both sides; the notebook's model attains the value, a CP-SAT model with one literal per "
    "nurse and shift proves that fewer nurses are not enough",
)
def _():
    run = cells("add_reservoir", "cp_model.CpModel()", "demand_change_at_t =", "nurse_scheduled = [", "actives += ")
    level = list(itertools.accumulate(run["demand_change_at_t"]))
    model, shifts = cp_model.CpModel(), []
    for first, last in run["nurse_availabilities"]:
        hours = [(b, e) for b in range(first, last) for e in range(b + 1, min(last, b + run["max_shift_length"]) + 1)]
        own = [(b, e, model.new_bool_var("")) for b, e in hours]
        model.add_at_most_one(literal for _, _, literal in own)
        shifts += own
    for hour, demand in enumerate(level):
        working = sum(literal for b, e, literal in shifts if b <= hour < e)
        model.add_linear_constraint(working, demand, demand + 2)
    fewest = best(model, "minimize", sum(literal for _, _, literal in shifts)).objective_value
    run["model"].add(sum(run["nurse_scheduled"]) == int(fewest))
    assert cp_model.CpSolver().solve(run["model"]) == cp_model.OPTIMAL
    return {"objective": fewest}


@case(
    "constraints/piecewise_linear.py",
    "chapters/advanced_modelling.md, chapters/coding_patterns.md",
    kind="published",
    note="output printed in the chapter; the code needs the package cpsat-utils",
)
def _():
    text = (UPSTREAM / "chapters/advanced_modelling.md").read_text()
    amount = {f"component{k}": int(v) for v, k in re.findall(r"^Buy (\d+) of component (\d)", text, flags=re.M)}
    amount |= {f"product{k}": int(v) for v, k in re.findall(r"^Produce (\d+) of product (\d)", text, flags=re.M)}
    return {"objective": float(re.search(r"^Overall gain: ([\d.]+)", text, flags=re.M)[1]), "amount": amount}


# routing ------------------------------------------------------------------------------------------------------------
@case("routing/circuit.py", "chapters/advanced_modelling.md", note="graph of tests/test_circuit.py")
def _():
    graph = "{(0, 1): 13, (1, 0): 17, (1, 2): 16, (2, 1): 19, (0, 2): 22, (2, 0): 14, (3, 0): 15, (3, 1): 28, "
    graph += "(3, 2): 25, (0, 3): 24, (1, 3): 11, (2, 3): 27}"
    run = block("advanced_modelling", "add_circuit([", {"{(0, 1): 13, (1, 0): 17, ...(2, 3): 27}": graph})
    following, tour = dict(run["tour"]), [0]
    while following[tour[-1]] != 0:
        tour.append(following[tour[-1]])
    return {"objective": run["solver"].objective_value, "tour": tour}


@case("routing/shortest_path.py", "chapters/advanced_modelling.md", note="graph of tests/test_circuit.py")
def _():
    graph = "{(0, 1): 13, (1, 0): 17, (1, 2): 16, (2, 1): 19, (0, 2): 22, (2, 0): 14, (3, 1): 28, (3, 2): 25, "
    graph += "(0, 3): 30, (1, 3): 11, (2, 3): 27}"
    run = block("advanced_modelling", "target_vertex = 3", {"{(0, 1): 13, (1, 0): 17, ...(2, 3): 27}": graph})
    return {"objective": run["solver"].objective_value, "arcs": sorted(map(list, run["path"]))}


def with_costs(name, call, data):
    """Run a circuit example with the arc costs of a data file."""
    costs = {(a, b): v for a, row in enumerate(matrix(data)) for b, v in enumerate(row) if a != b}
    replace = {call: "FROZEN_COSTS"}
    if "n = 100" in (UPSTREAM / name).read_text():
        replace["n = 100"] = f"n = {len(matrix(data))}"
    return script(name, replace, FROZEN_COSTS=costs)


@case(
    "routing/tsp.py",
    "examples/add_circuit.py, examples/embedding_cpsat/tsp_solver.py, examples/optimization_api/app/solver.py",
    note="60 instead of 150 nodes; the first script was executed",
)
def _():
    run = with_costs("examples/add_circuit.py", "generate_random_graph(150)", "costs_tsp.csv")
    return {"objective": run["solver"].objective_value, "n_nodes": len(run["tour"])}


@case("routing/tsp_budget.py", "examples/add_circuit_budget.py", note="40 instead of 100 nodes")
def _():
    run = with_costs("examples/add_circuit_budget.py", "generate_random_graph(n)", "costs_budget.csv")
    return {"objective": run["solver"].objective_value}


@case("routing/multi_tsp.py", "examples/add_circuit_multi_tour.py", note="40 instead of 100 nodes")
def _():
    run = with_costs("examples/add_circuit_multi_tour.py", "generate_random_graph(n)", "costs_multi_tour.csv")
    return {"objective": run["solver"].objective_value}


@case(
    "routing/cvrp.py",
    "examples/cvrp/cvrp_mtz.py, examples/cvrp/cvrp_multi_circuit.py, examples/cvrp/cvrp_circuit.py",
    note="random instance of generate_instance.py with 12 customers",
)
def _():
    import networkx as nx
    from cvrp.cvrp_circuit import CvrpDuplicatedCircuits
    from cvrp.cvrp_mtz import CvrpVanillaMtz
    from cvrp.cvrp_multi_circuit import CvrpMultiCircuit

    graph = nx.Graph()
    points = rows("cvrp.csv")
    for k, row in enumerate(points):
        graph.add_node(k, demand=row["demand"])
    for (a, p), (b, q) in itertools.combinations(enumerate(points), 2):
        graph.add_edge(a, b, weight=round(((p["x"] - q["x"]) ** 2 + (p["y"] - q["y"]) ** 2) ** 0.5))
    capacity = 12
    built = [
        CvrpVanillaMtz(graph, 0, capacity),
        CvrpMultiCircuit(graph, 0, capacity),
        CvrpDuplicatedCircuits(graph, 0, capacity, num_vehicles=3),
    ]
    values = []
    for problem in built:
        problem.minimize_weight()
        solver = cp_model.CpSolver()
        assert solver.solve(problem.model) == cp_model.OPTIMAL
        values.append(solver.objective_value)
    assert values[0] == values[1]
    return {"any_fleet": values[0], "limited_fleet": values[2]}


# scheduling ---------------------------------------------------------------------------------------------------------
@case(
    "scheduling/conference_room.py",
    "examples/add_no_overlap_scheduling.py, chapters/advanced_modelling.md",
    note="objective added on both sides",
)
def _():
    run = snippet("advanced_modelling/meeting_model")
    return {"objective": best(run["model"], "minimize", sum(run["start_time_vars"].values())).objective_value}


@case(
    "scheduling/conference_two_rooms.py",
    "examples/scheduling_multi_resources.ipynb, chapters/advanced_modelling.md",
    note="objective added on both sides",
)
def _():
    helpers = snippet("advanced_modelling/meeting_helpers")
    names = {key: helpers[key] for key in ("namedtuple", "t_to_idx", "MeetingInfo")}
    names |= {"meetings": block("advanced_modelling", '"meeting_g"', **names)["meetings"]}
    run = block("advanced_modelling", "optional_fixed_size_interval_var(\n            start=start", **names)
    names |= {key: run[key] for key in ("model", "rooms", "room_vars", "interval_vars")}
    block("advanced_modelling", "for name, room_dict in", **names)
    return {"objective": best(run["model"], "minimize", sum(run["start_time_vars"].values())).objective_value}


@case(
    "scheduling/nurse_rostering.py",
    "examples/tdd/nurserostering/solver.py, chapters/test_driven_optimization.md",
    note="test_fixed_instance of examples/tdd/tests/test_full_instances.py; its docstring shows an older value",
)
def _():
    from nurserostering.solver import NurseRosteringModel

    solutions = []
    original = NurseRosteringModel.solve

    def solve(self, *args, **kwargs):
        solutions.append(original(self, *args, **kwargs))
        return solutions[-1]

    NurseRosteringModel.solve = solve
    script("examples/tdd/tests/test_full_instances.py")["test_fixed_instance"]()
    return {"objective": solutions[0].objective_value}


# packing ------------------------------------------------------------------------------------------------------------
@case("packing/rectangle_packing.py", "examples/add_no_overlap_2d.ipynb", note="Any packing is a solution.")
def _():
    run = cells("add_no_overlap_2d", "# Instance", "model = cp_model.CpModel()", "# We have to create the variable")
    solver = cp_model.CpSolver()
    return {"feasible": solver.solve(run["model"]) == cp_model.OPTIMAL}


@case(
    "packing/rectangle_knapsack.py",
    "evaluations/packing/solver/knapsack_wo_rotations.py, evaluations/packing/solver/knapsack_with_rotations.py, "
    "chapters/advanced_modelling.md",
    note="part of instance_1.json in a smaller container",
)
def _():
    from packing.solver._instance import Container, Instance, Rectangle
    from packing.solver.knapsack_with_rotations import RectangleKnapsackWithRotationsModel
    from packing.solver.knapsack_wo_rotations import RectangleKnapsackWithoutRotationsModel

    boxes = json.loads((UPSTREAM / "evaluations/packing/instances/instance_1.json").read_text())["rectangles"][:12]
    boxes = [Rectangle(width=b["width"], height=b["height"], value=b["width"] + b["height"]) for b in boxes]
    instance = Instance(container=Container(width=15, height=12), rectangles=boxes)

    def value(model_class, problem):
        solver = cp_model.CpSolver()
        assert solver.solve(model_class(problem).model) == cp_model.OPTIMAL
        return solver.objective_value

    two = [Rectangle(width=2, height=3), Rectangle(width=4, height=5)]
    chapter = Instance(container=Container(width=10, height=10), rectangles=two)
    return {
        "chapter": value(RectangleKnapsackWithRotationsModel, chapter),
        "without_rotation": value(RectangleKnapsackWithoutRotationsModel, instance),
        "with_rotation": value(RectangleKnapsackWithRotationsModel, instance),
    }


# patterns -----------------------------------------------------------------------------------------------------------
@case("patterns/multi_objective_knapsack.py", "chapters/coding_patterns.md, examples/patterns_multi_objective.ipynb")
def _():
    run = snippet("coding_patterns/multi_objective_usage")
    return {"value": run["solution_1"].objective, "least_weight": run["solution_2"].objective}


@case("patterns/knapsack_extensions.py", "chapters/coding_patterns.md")
def _():
    run = snippet("coding_patterns/knapsack_data")
    names = {key: run[key] for key in ("KnapsackInstance", "KnapsackSolverConfig", "KnapsackSolution")}
    names["KnapsackSolver"] = block("coding_patterns", "def prohibit_combination", **names)["KnapsackSolver"]
    keep_first = {"solver.prohibit": "first = solution\nsolver.prohibit"}
    first = block(
        "coding_patterns",
        "solver.prohibit_combination(0, 1)",
        keep_first,
        **names,
    )
    return {"original": first["first"].objective, "without_pair": first["solution"].objective}


WEIGHTS = [23, 31, 29, 44, 53, 38, 63, 85, 89, 82]
VALUES = [92, 57, 49, 68, 60, 43, 67, 84, 87, 72]


@case(
    "patterns/two_knapsacks.py",
    "chapters/coding_patterns.md",
    note="The constraints and the objective of the sketched class were executed; the capacities are not upstream data.",
)
def _():
    data = types.SimpleNamespace(weights=WEIGHTS, values=VALUES, capacity_1=100, capacity_2=95, capacity_total=180)
    names = {"KnapsackInstance": object, "instance": data}
    names["_ItemSelectionVars"] = block("coding_patterns", "class _ItemSelectionVars", **names)["_ItemSelectionVars"]
    solver_class = block("coding_patterns", "self._knapsack_a = ", **names)["KnapsackSolver"]
    solver_class.instance, solver_class.model = data, cp_model.CpModel()
    problem = solver_class()
    problem._add_constraints()
    problem._add_objective()
    solver = cp_model.CpSolver()
    assert solver.solve(problem.model) == cp_model.OPTIMAL
    return {"objective": solver.objective_value}


@case(
    "patterns/knapsack_bonus.py",
    "chapters/coding_patterns.md",
    kind="derived",
    note="The class in the chapter never adds the capacity constraint and would pack all items (869 on this data). The "
    "reference is the upstream class plus that constraint. The bonuses are not upstream data.",
)
def _():
    run = snippet("coding_patterns/knapsack_data")
    names = {key: run[key] for key in ("KnapsackInstance", "KnapsackSolverConfig", "KnapsackSolution")}
    names["Tuple"] = tuple
    names["_ItemSelectionVars"] = block("coding_patterns", "class _ItemSelectionVars", **names)["_ItemSelectionVars"]
    names["_CombiVariables"] = block("coding_patterns", "class _CombiVariables", **names)["_CombiVariables"]
    solver_class = block("coding_patterns", "def add_bonus", **names)["KnapsackSolver"]
    instance = names["KnapsackInstance"](weights=WEIGHTS, values=VALUES, capacity=165)
    problem = solver_class(instance, names["KnapsackSolverConfig"](time_limit=60, opt_tol=0, log_search_progress=False))
    for bonus in ((3, 7, 40), (4, 9, 120), (1, 6, 30)):
        problem.add_bonus(*bonus)
    problem.model.add(problem._item_vars.used_weight() <= instance.capacity)
    return {"objective": problem.solve().objective}


@case(
    "patterns/lns_knapsack.py",
    "examples/lns_knapsack.ipynb, chapters/lns.md",
    note="1000 instead of a million items; the greedy value and the optimum are compared, the search itself is random",
)
def _():
    run = cells("lns_knapsack", "import typing", "class Item:", "def greedy_solution", "def solve_knapsack")
    items = [run["Item"](row["weight"], row["value"]) for row in rows("knapsack_lns.csv")]
    instance = run["Instance"](items, math.ceil(sum(item.weight for item in items) * 0.1))
    return {
        "greedy": run["value"](run["greedy_solution"](instance)),
        "optimum": run["value"](run["solve_knapsack"](instance)),
        "lns_between_greedy_and_optimum": True,
    }


@case(
    "patterns/facility_location.py",
    "evaluations/flp/solve.py",
    note="random instance; the relaxations are computed with GLOP",
)
def _():
    import solve as flp
    from ortools.linear_solver.python import model_builder

    opening, *allocation = matrix("facility_location.csv")
    instance = types.SimpleNamespace(
        is_integral=True,
        num_facilities=len(opening),
        num_clients=len(allocation),
        opening_cost=opening,
        iter_facilities=lambda: range(len(opening)),
        iter_clients=lambda: range(len(allocation)),
        get_allocation_cost=lambda client, facility: allocation[client][facility],
    )
    values = [solver(instance, 900)[1] for solver in (flp.solve1, flp.solve2, flp.solve3)]
    assert len(set(values)) == 1

    def relaxation(per_pair):
        model = model_builder.Model()
        x = [model.new_num_var(0, 1, f"x{j}") for j in range(len(opening))]
        y = [[model.new_num_var(0, 1, f"y{i}_{j}") for j in range(len(opening))] for i in range(len(allocation))]
        for row in y:
            model.add(sum(row) == 1)
        for j, facility in enumerate(x):
            if per_pair:
                for row in y:
                    model.add(row[j] <= facility)
            else:
                model.add(sum(row[j] for row in y) <= len(y) * facility)
        cost = sum(c * v for c, v in zip(opening, x))
        model.minimize(cost + sum(c * v for costs, row in zip(allocation, y) for c, v in zip(costs, row)))
        solver = model_builder.Solver("glop")
        assert solver.solve(model) == model_builder.SolveStatus.OPTIMAL
        return solver.objective_value

    return {
        "per_pair": values[0],
        "per_facility": values[1],
        "per_pair_relaxation": relaxation(True),
        "per_facility_relaxation": relaxation(False),
    }


# mathopt ------------------------------------------------------------------------------------------------------------
@case("mathopt/stigler_diet.py", "chapters/mathopt.md")
def _():
    run = block("mathopt", 'foods = ["Wheat Flour"')
    servings = {food.lower().replace(" ", "_"): run["values"][run["servings"][food]] for food in run["foods"]}
    return {"objective": run["result"].objective_value(), "servings": servings}


@case("mathopt/set_cover.py", "chapters/mathopt.md")
def _():
    return {"objective": block("mathopt", "subsets = {")["total_cost"]}


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float):
        return int(round(value)) if abs(value - round(value)) < 1e-9 else float(f"{value:.12g}")
    return value


def main():
    target = HERE / "expected.json"
    known = json.loads(target.read_text()) if target.exists() else {}
    for model, (function, source, kind, options) in CASES.items():
        if sys.argv[2:] and not any(part in model for part in sys.argv[2:]):
            continue
        known[f"models/{model}"] = {"source": source, "kind": kind, **options, "expected": clean(function())}
        print(model, str(known[f"models/{model}"]["expected"])[:110], file=sys.stderr, flush=True)
        target.write_text(json.dumps(dict(sorted(known.items())), indent=1) + "\n")


if __name__ == "__main__":
    main()

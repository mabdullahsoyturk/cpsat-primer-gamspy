# CP-SAT Primer models in GAMSPy

GAMSPy translations of the models in
[The CP-SAT Primer](https://github.com/d-krupke/cpsat-primer) by Dominik Krupke:
the constraints that the primer explains (all different, circuit, no overlap,
reservoir, automaton, element and others), the vehicle routing models, nurse
rostering, rectangle packing, multi-objective optimization and large
neighbourhood search. CP-SAT constraints are written as mixed integer models.

Translated from `d-krupke/cpsat-primer` at commit
`ff65fdd98235ecd2185fd006045fe41b544d7d8f`. This is an independent adaptation,
not affiliated with the authors of the primer.

## Usage

```sh
uv sync
uv run gamspy install solver scip --use-uv
uv run python models/routing/circuit.py   # run one model
uv run pytest -n auto                     # compare every model with its reference value
```

CPLEX and CONOPT come with GAMSPy; the second command adds SCIP. Some models exceed the size limits of the
free license and need a full or academic GAMSPy license.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`. The reference values come from the CP-SAT code
of the primer: the script extracts the snippets from the chapters, runs them
together with the example scripts and notebook cells, and records only results
that CP-SAT proves optimal.

```sh
uv run --group oracle python oracle/run_reference.py <checkout of d-krupke/cpsat-primer>
```

- Many snippets only show a constraint and have no objective. An objective was
  then added on both sides, to have a value to compare. The docstrings name it.
- Random instances were drawn with the upstream generators and seed 0 and stored
  in `data/` by `oracle/make_data.py`. Some are smaller than upstream, so that
  they are solved to optimality in a short time.
- `piecewise_linear` is compared with the output printed in the chapter.
- `reservoir_nurses` and `knapsack_bonus` are compared with a derived value; the
  reason is in the `note` in `oracle/expected.json`.

Remarks on the upstream code: the class with pair bonuses in
`chapters/coding_patterns.md` never adds the capacity constraint, and
`add_circuit_multi_tour.py` creates one variable per arc instead of one per node
(the extra ones are unused).

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [basics/first_model](models/basics/first_model.py) | First example: two integer variables and one constraint (chapters/example.md). | `chapters/example.md` | executed |
| [basics/intersecting_lines](models/basics/intersecting_lines.py) | Two lines that meet in a fractional point (chapters/modelling.md, Linear Constraints). | `chapters/modelling.md` | executed |
| [basics/knapsack](models/basics/knapsack.py) | Introductory knapsack problem (chapters/intro.md). | `chapters/intro.md` | executed |
| [basics/lexicographic_objectives](models/basics/lexicographic_objectives.py) | Optimize a second objective without losing on the first one (chapters/modelling.md, Objectives). | `chapters/modelling.md` | executed |
| [basics/negated_literals](models/basics/negated_literals.py) | An objective with negated literals (chapters/modelling.md, Objectives). | `chapters/modelling.md` | executed |
| [constraints/abs_min_max](models/constraints/abs_min_max.py) | Absolute value, maximum and minimum of integer variables (chapters/modelling.md). | `chapters/modelling.md` | executed |
| [constraints/all_different](models/constraints/all_different.py) | Different integers (chapters/modelling.md, All Different). | `chapters/modelling.md` | executed |
| [constraints/allowed_assignments](models/constraints/allowed_assignments.py) | Allowed and forbidden combinations of employees (chapters/modelling.md, Domains and Combinations). | `chapters/modelling.md` | executed |
| [constraints/arithmetic](models/constraints/arithmetic.py) | Product, modulo and division of integer variables (chapters/modelling.md, Multiplication, Division, and Modulo). | `chapters/modelling.md` | executed |
| [constraints/automaton](models/constraints/automaton.py) | All words of length four that an automaton accepts (chapters/advanced_modelling.md, Automaton Constraints). | `chapters/advanced_modelling.md` | executed |
| [constraints/conditional_constraints](models/constraints/conditional_constraints.py) | Choose a truck; its capacity and the driver's licence depend on the choice (chapters/modelling.md, Reification). | `chapters/modelling.md` | executed |
| [constraints/element](models/constraints/element.py) | Value of an array at a variable index (chapters/modelling.md, Element/Array Constraints). | `chapters/modelling.md` | executed |
| [constraints/expression_domain](models/constraints/expression_domain.py) | A linear expression with a domain that has holes (chapters/modelling.md, Domains and Combinations). | `chapters/modelling.md` | executed |
| [constraints/graph_coloring](models/constraints/graph_coloring.py) | Graph colouring with the smallest largest colour (examples/add_all_different.ipynb). | `examples/add_all_different.ipynb` | executed |
| [constraints/inverse](models/constraints/inverse.py) | Two permutations that are inverse to each other (chapters/modelling.md, Element/Array Constraints). | `chapters/modelling.md` | executed |
| [constraints/piecewise_linear](models/constraints/piecewise_linear.py) | Buy components and sell products with piecewise linear costs and gains (chapters/advanced_modelling.md). | `chapters/advanced_modelling.md, chapters/coding_patterns.md` | published |
| [constraints/reservoir_nurses](models/constraints/reservoir_nurses.py) | Shifts of nurses so that the demand is covered with at most two extra nurses (examples/add_reservoir.ipynb). | `examples/add_reservoir.ipynb, chapters/advanced_modelling.md` | derived |
| [constraints/reservoir_production](models/constraints/reservoir_production.py) | Least production of machine A when the stock may not become negative (chapters/advanced_modelling.md, Reservoir). | `chapters/advanced_modelling.md` | executed |
| [mathopt/set_cover](models/mathopt/set_cover.py) | Weighted set cover (chapters/mathopt.md). | `chapters/mathopt.md` | executed |
| [mathopt/stigler_diet](models/mathopt/stigler_diet.py) | Simplified Stigler diet (chapters/mathopt.md). | `chapters/mathopt.md` | executed |
| [packing/rectangle_knapsack](models/packing/rectangle_knapsack.py) | Pack the most valuable rectangles, with and without rotation (evaluations/packing/solver). | `evaluations/packing/solver/knapsack_wo_rotations.py, evaluations/packing/solver/knapsack_with_rotations.py, chapters/advanced_modelling.md` | executed |
| [packing/rectangle_packing](models/packing/rectangle_packing.py) | Pack 24 rectangles into a container of 40 by 15 (examples/add_no_overlap_2d.ipynb). | `examples/add_no_overlap_2d.ipynb` | executed |
| [patterns/facility_location](models/patterns/facility_location.py) | Uncapacitated facility location in two formulations (evaluations/flp/solve.py). | `evaluations/flp/solve.py` | executed |
| [patterns/knapsack_bonus](models/patterns/knapsack_bonus.py) | Knapsack with a bonus for pairs of items (chapters/coding_patterns.md, Lazy Variable Construction). | `chapters/coding_patterns.md` | derived |
| [patterns/knapsack_extensions](models/patterns/knapsack_extensions.py) | Knapsack that is extended after the first solve (chapters/coding_patterns.md, Solver Class). | `chapters/coding_patterns.md` | executed |
| [patterns/lns_knapsack](models/patterns/lns_knapsack.py) | Large neighbourhood search for the knapsack problem (examples/lns_knapsack.ipynb, chapters/lns.md). | `examples/lns_knapsack.ipynb, chapters/lns.md` | executed |
| [patterns/multi_objective_knapsack](models/patterns/multi_objective_knapsack.py) | Knapsack with a second objective: least weight with 95 % of the best value (chapters/coding_patterns.md). | `chapters/coding_patterns.md, examples/patterns_multi_objective.ipynb` | executed |
| [patterns/two_knapsacks](models/patterns/two_knapsacks.py) | Two knapsacks with a common weight limit (chapters/coding_patterns.md, Variable Containers). | `chapters/coding_patterns.md` | executed |
| [routing/circuit](models/routing/circuit.py) | Shortest round trip in a small directed graph (chapters/advanced_modelling.md, add_circuit). | `chapters/advanced_modelling.md` | executed |
| [routing/cvrp](models/routing/cvrp.py) | Capacitated vehicle routing with and without a fleet limit (examples/cvrp). | `examples/cvrp/cvrp_mtz.py, examples/cvrp/cvrp_multi_circuit.py, examples/cvrp/cvrp_circuit.py` | executed |
| [routing/multi_tsp](models/routing/multi_tsp.py) | At most two round trips that visit all nodes (examples/add_circuit_multi_tour.py). | `examples/add_circuit_multi_tour.py` | executed |
| [routing/shortest_path](models/routing/shortest_path.py) | Shortest path in a small directed graph (chapters/advanced_modelling.md, Creative usage of add_circuit). | `chapters/advanced_modelling.md` | executed |
| [routing/tsp](models/routing/tsp.py) | Travelling salesman problem with random arc costs (examples/add_circuit.py). | `examples/add_circuit.py, examples/embedding_cpsat/tsp_solver.py, examples/optimization_api/app/solver.py` | executed |
| [routing/tsp_budget](models/routing/tsp_budget.py) | Round trip through as many nodes as possible within a budget (examples/add_circuit_budget.py). | `examples/add_circuit_budget.py` | executed |
| [scheduling/conference_room](models/scheduling/conference_room.py) | Four meetings in one conference room (examples/add_no_overlap_scheduling.py). | `examples/add_no_overlap_scheduling.py, chapters/advanced_modelling.md` | executed |
| [scheduling/conference_two_rooms](models/scheduling/conference_two_rooms.py) | Seven meetings in two conference rooms (chapters/advanced_modelling.md, Scheduling for Multiple Resources). | `examples/scheduling_multi_resources.ipynb, chapters/advanced_modelling.md` | executed |
| [scheduling/nurse_rostering](models/scheduling/nurse_rostering.py) | Nurse rostering with preferences and contractors (examples/tdd/nurserostering, chapters/test_driven_optimization.md). | `examples/tdd/nurserostering/solver.py, chapters/test_driven_optimization.md` | executed |

## Not translated

- Solver parameters, logs, hints, callbacks, presolve and benchmarking
  (`parameters.md`, `understanding_the_log.md`, `benchmarking.md`): no models.
- Fragments of `modelling.md` and `advanced_modelling.md` that only show how to
  create variables, intervals or boolean constraints, including
  `add_cumulative`. The primer has no complete cumulative model.
- `mathopt.md`: the fragments that show the interface. Its two complete examples
  are translated.
- `building_an_optimization_api.md`, `examples/optimization_api`,
  `examples/embedding_cpsat`: web service and user interface around the model in
  `routing/tsp`.
- `add_circuit_comparison.ipynb`, `add_no_overlap_2d_parameters.ipynb`,
  `add_no_overlap_2d_scaling.ipynb`, `examples/a_b_comparison`,
  `evaluations/tsp`: benchmarks and plots of models that are translated.
- `lns.md`, second example: neighbourhoods for the travelling salesman problem
  are described in the text without code.
- Variants of the knapsack class that differ in the interface only (logging, data
  classes, warm start).

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), as the original; see
[LICENSE](LICENSE). Original work: "The CP-SAT Primer: Using and Understanding
Google OR-Tools' CP-SAT Solver" by Dominik Krupke with contributions by Leon Lan,
Michael Perk and others, <https://github.com/d-krupke/cpsat-primer>. Changes were
made: the models were rewritten for GAMSPy, some with other instances or an added
objective as described above.

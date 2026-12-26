"""Draw the random instances in data/ with the upstream generators and seed 0.

python oracle/make_data.py <checkout of d-krupke/cpsat-primer>
"""

import importlib.util
import random
import sys
from pathlib import Path

UPSTREAM = Path(sys.argv[1]).resolve()
DATA = Path(__file__).resolve().parent.parent / "data"


def load(name):
    """Import an upstream script; its main part does not run."""
    spec = importlib.util.spec_from_file_location(Path(name).stem, UPSTREAM / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def costs(script, nodes, target):
    graph = load(script).generate_random_graph(nodes, seed=0)
    rows = [",".join(str(graph.get((a, b), 0)) for b in range(nodes)) for a in range(nodes)]
    (DATA / target).write_text("\n".join(rows) + "\n")


def main():
    import networkx as nx

    costs("examples/add_circuit.py", 60, "costs_tsp.csv")
    costs("examples/add_circuit_budget.py", 40, "costs_budget.csv")
    costs("examples/add_circuit_multi_tour.py", 40, "costs_multi_tour.csv")

    random.seed(0)
    graph = load("examples/cvrp/generate_instance.py").generate_random_euclidean_graph_with_demands(n=13)
    rows = [f"{x},{y},{q}" for _, (x, y), q in ((v, a["pos"], a["demand"]) for v, a in graph.nodes(data=True))]
    (DATA / "cvrp.csv").write_text("x,y,demand\n" + "\n".join(rows) + "\n")

    edges = nx.connected_caveman_graph(8, 8).edges()
    (DATA / "caveman_edges.csv").write_text("v,w\n" + "".join(f"{v},{w}\n" for v, w in edges))

    # lns_knapsack.ipynb, random_instance(1000, 0.1); patterns_multi_objective.ipynb and flp have no usable instance.
    random.seed(0)
    rows = []
    for _ in range(1000):
        weight = random.randint(10, 1000)
        rows.append((weight, round(random.triangular(1, 100, 5) * weight)))
    (DATA / "knapsack_lns.csv").write_text("weight,value\n" + "".join(f"{w},{v}\n" for w, v in rows))

    # Facility location: upstream refers to external instances. 20 clients, 8 facilities, integer costs.
    random.seed(0)
    rows = [[random.randint(200, 400) for _ in range(8)]]
    rows += [[random.randint(10, 100) for _ in range(8)] for _ in range(20)]
    (DATA / "facility_location.csv").write_text("".join(",".join(map(str, row)) + "\n" for row in rows))


if __name__ == "__main__":
    main()

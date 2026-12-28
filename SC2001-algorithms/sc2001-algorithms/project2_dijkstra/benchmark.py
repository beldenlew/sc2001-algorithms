"""Compare the two Dijkstra versions on sparse, dense and worst-case graphs.

    python benchmark.py --quick        small run, a few seconds
    python benchmark.py --full         the experiment behind the README (a few minutes)
    python benchmark.py --plots-only   redraw the plots from results/benchmark_results.csv
"""
import argparse
import csv
import gc
import math
import statistics
import time
from pathlib import Path

from dijkstra import (build_adjacency_lists, build_adjacency_matrix, dijkstra_list_heap,
                      dijkstra_matrix_array)
from graphs import adversarial_graph, random_graph

RESULTS = Path(__file__).parent / "results"
VERSIONS = (("matrix_array", dijkstra_matrix_array), ("list_heap", dijkstra_list_heap))
FIELDS = ["experiment", "version", "V", "E", "pq_comparisons", "relax_comparisons",
          "edge_probes", "decrease_keys", "cpu_time_seconds"]


def degree_ladder(n):
    """Average out-degrees 2, 4, 8, ... and finally n-1, the complete graph."""
    degrees, d = [], 2
    while d < n - 1:
        degrees.append(d)
        d *= 2
    return degrees + [n - 1]


def build_plan(full):
    """List of (experiment, V, E) cases to run."""
    if full:
        fixed_v, sparse = [250, 500, 1000], [250, 500, 1000, 2000, 4000, 8000]
        dense, worst = [100, 200, 400, 800, 1200, 1600, 2000], [50, 100, 200, 400, 800, 1200]
    else:
        fixed_v, sparse = [100, 200], [100, 200, 400, 800]
        dense, worst = [50, 100, 200, 400], [20, 40, 80, 160]
    plan = [("vary_E", n, d * n) for n in fixed_v for d in degree_ladder(n)]
    plan += [("sparse", n, 5 * n) for n in sparse]
    plan += [("dense", n, n * (n - 1) // 2) for n in dense]
    plan += [("worst_case", 2 * k + 1, k + k * k) for k in worst]
    return plan


def median_time(fn, graph, repeats):
    """Median CPU time of several runs. Garbage collection is paused while timing."""
    times = []
    for _ in range(repeats):
        gc.collect()
        gc.disable()
        start = time.process_time()
        result = fn(graph, 0)
        times.append(time.process_time() - start)
        gc.enable()
    return statistics.median(times), result


def run_experiment(plan, repeats, path):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for experiment, n, m in plan:
            if experiment == "worst_case":
                edges = adversarial_graph((n - 1) // 2)
            else:
                edges = random_graph(n, m, seed=2001 + 7919 * n + m)
            graphs = {"matrix_array": build_adjacency_matrix(n, edges),
                      "list_heap": build_adjacency_lists(n, edges)}
            distances, seconds = [], []
            for version, fn in VERSIONS:
                cpu, res = median_time(fn, graphs[version], repeats)
                distances.append(res.dist)
                seconds.append(cpu)
                writer.writerow({"experiment": experiment, "version": version, "V": n, "E": m,
                                 "pq_comparisons": res.pq_comparisons,
                                 "relax_comparisons": res.relax_comparisons,
                                 "edge_probes": res.edge_probes, "decrease_keys": res.decrease_keys,
                                 "cpu_time_seconds": f"{cpu:.6f}"})
            f.flush()
            assert distances[0] == distances[1], "the two versions disagree"
            print(f"{experiment:10s} V={n:<5} E={m:<8} matrix {seconds[0]:8.4f}s   heap {seconds[1]:8.4f}s")


def load(path):
    with open(path, newline="") as f:
        return [{**r, "V": int(r["V"]), "E": int(r["E"]), "time": float(r["cpu_time_seconds"])}
                for r in csv.DictReader(f)]


def select(rows, experiment, version, V=None):
    picked = [r for r in rows if r["experiment"] == experiment and r["version"] == version
              and V in (None, r["V"])]
    return sorted(picked, key=lambda r: (r["V"], r["E"]))


def growth_exponent(rows):
    """Slope of log(time) against log(V): about 2 means time grows like V^2."""
    return statistics.linear_regression([math.log(r["V"]) for r in rows],
                                        [math.log(r["time"]) for r in rows]).slope


def make_plots(rows, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullFormatter

    styles = (("matrix_array", "#D97706", "Matrix + array"), ("list_heap", "#0F766E", "Lists + min-heap"))

    def draw(ax, experiment, x, xlabel, V=None):
        for version, color, label in styles:
            data = select(rows, experiment, version, V)
            ax.loglog([r[x] for r in data], [r["time"] for r in data], "o-", color=color, label=label)
        ax.set_xlabel(xlabel)
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.grid(True, color="#D1D5DB", linewidth=0.7)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend()

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, experiment, title in zip(axes, ("sparse", "dense", "worst_case"),
                                     ("Sparse: E = 5V", "Dense: E = V(V-1)/2", "Worst case for the heap")):
        draw(ax, experiment, "V", "Vertices V")
        ax.set_title(title)
    axes[0].set_ylabel("CPU time (s)")
    fig.tight_layout()
    fig.savefig(out / "time_vs_V.png", dpi=150)
    plt.close(fig)

    V = max(r["V"] for r in rows if r["experiment"] == "vary_E")
    fig, ax = plt.subplots(figsize=(7.2, 4))
    draw(ax, "vary_E", "E", f"Edges E   (V = {V})", V)
    ax.set_ylabel("CPU time (s)")
    fig.tight_layout()
    fig.savefig(out / "time_vs_E.png", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--full", action="store_true")
    mode.add_argument("--plots-only", action="store_true")
    parser.add_argument("--repeats", type=int, default=3, help="timing repeats; the median is kept")
    parser.add_argument("--out", type=Path, default=None, help="folder for the results")
    args = parser.parse_args()

    out = args.out or (RESULTS if args.plots_only else RESULTS.parent / "my_results")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "benchmark_results.csv"
    if not args.plots_only:
        run_experiment(build_plan(args.full), args.repeats, path)
    rows = load(path)
    for experiment in ("sparse", "dense", "worst_case"):
        for version, _ in VERSIONS:
            print(f"{experiment:10s} {version:12s} time grows like V^{growth_exponent(select(rows, experiment, version)):.2f}")
    make_plots(rows, out)
    print(f"Results are in {out}")


if __name__ == "__main__":
    main()

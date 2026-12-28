"""Solve the project's instances, and check that the running time really is O(nC).

    python benchmark.py --instances    print the DP tables for P(16) and P(12)
    python benchmark.py --scaling      time larger and larger inputs (under a minute)
    python benchmark.py --plots-only   redraw the plots from results/scaling_results.csv
"""
import argparse
import csv
import random
import statistics
import time
from pathlib import Path

from knapsack import NO_ITEM, knapsack_bottom_up, reconstruct, subproblem_graph

RESULTS = Path(__file__).parent / "results"
FIELDS = ["experiment", "n", "C", "evaluations", "cpu_time_seconds"]
INSTANCES = ((16, [4, 5, 8], [7, 6, 9]), (12, [5, 6, 7], [7, 6, 9]))  # (C, weights, profits)


def print_instance(C, w, p):
    res = knapsack_bottom_up(C, w, p)
    counts, _, unused = reconstruct(res, w)
    print(f"\nw = {w}, p = {p}")
    print("c        " + " ".join(f"{c:>3}" for c in range(C + 1)))
    print("P(c)     " + " ".join(f"{v:>3}" for v in res.P))
    print("last obj " + " ".join(f"{'-' if i == NO_ITEM else i:>3}" for i in res.choice))
    print(f"P({C}) = {res.P[C]}, using {counts} of each object, {unused} capacity left over")


def random_instance(n, seed):
    rng = random.Random(seed)
    return [rng.randint(2, 200) for _ in range(n)], [rng.randint(1, 1000) for _ in range(n)]


def run_scaling(path, repeats=3):
    plan = [("vary_C", 10, 10_000 * 2 ** k) for k in range(8)]
    plan += [("vary_n", n, 100_000) for n in (5, 10, 20, 40, 80, 160)]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for experiment, n, C in plan:
            w, p = random_instance(n, seed=3000 + n)
            times = []
            for _ in range(repeats):
                start = time.process_time()
                res = knapsack_bottom_up(C, w, p)
                times.append(time.process_time() - start)
            cpu = statistics.median(times)
            writer.writerow({"experiment": experiment, "n": n, "C": C, "evaluations": res.evaluations,
                             "cpu_time_seconds": f"{cpu:.6f}"})
            print(f"n={n:<4} C={C:<9,} {res.evaluations:>11,} evaluations  {cpu:7.3f}s")


def load(path):
    with open(path, newline="") as f:
        return [{"experiment": r["experiment"], "n": int(r["n"]), "C": int(r["C"]),
                 "evaluations": int(r["evaluations"]), "time": float(r["cpu_time_seconds"])}
                for r in csv.DictReader(f)]


def plot_scaling(rows, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, experiment, x, label in ((axes[0], "vary_C", "C", "Capacity C (millions)   (n = 10)"),
                                     (axes[1], "vary_n", "n", "Object types n   (C = 100,000)")):
        data = sorted((r for r in rows if r["experiment"] == experiment), key=lambda r: r[x])
        scale = 1e6 if x == "C" else 1
        ax.plot([r[x] / scale for r in data], [r["time"] for r in data], "o-", color="#0F766E")
        ax.set_xlabel(label)
        ax.set_ylim(bottom=0)
        ax.grid(True, color="#D1D5DB", linewidth=0.7)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("CPU time (s)")
    fig.tight_layout()
    fig.savefig(out / "scaling.png", dpi=150)
    plt.close(fig)


def plot_subproblems(C, w, p, out):
    """Every capacity P(C) needs, with an arrow for each recursive call."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import FancyArrowPatch

    colors = ["#0F766E", "#D97706", "#6D28D9"]
    nodes, edges = subproblem_graph(C, w)
    fig, ax = plt.subplots(figsize=(12, 4))
    for a, b, i in edges:
        ax.add_patch(FancyArrowPatch((C - a, 0), (C - b, 0), arrowstyle="-|>", mutation_scale=13,
                                     connectionstyle=f"arc3,rad={-0.5 if i % 2 == 0 else 0.5}",
                                     shrinkA=12, shrinkB=12, color=colors[i], lw=1.9))
    for c in range(C + 1):
        needed = c in nodes
        ax.scatter([C - c], [0], s=1000, zorder=3, facecolor="white", linewidth=1.7,
                   edgecolor="#111827" if needed else "#D1D5DB", linestyle="-" if needed else "--")
        ax.text(C - c, 0, str(c), ha="center", va="center", zorder=4, fontsize=12,
                color="#111827" if needed else "#9CA3AF")
    ax.legend(handles=[Line2D([0], [0], color=colors[i], lw=2.4, label=f"take object {i}: w = {w[i]}, p = {p[i]}")
                       for i in range(len(w))], loc="upper right")
    ax.text(-0.5, -2.6, "Dashed capacities are never needed", color="#6B7280")
    ax.set_xlim(-0.8, C + 0.8)
    ax.set_ylim(-3, 3)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "subproblem_graph.png", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--instances", action="store_true")
    mode.add_argument("--scaling", action="store_true")
    mode.add_argument("--plots-only", action="store_true")
    parser.add_argument("--out", type=Path, default=None, help="folder for the results")
    args = parser.parse_args()

    if args.instances:
        for instance in INSTANCES:
            print_instance(*instance)
        return
    out = args.out or (RESULTS if args.plots_only else RESULTS.parent / "my_results")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "scaling_results.csv"
    if args.scaling:
        run_scaling(path)
    plot_scaling(load(path), out)
    plot_subproblems(15, *INSTANCES[0][1:], out)
    print(f"Results are in {out}")


if __name__ == "__main__":
    main()

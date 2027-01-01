"""Benchmark hybrid sort against merge sort and plot the results.

    python benchmark.py --quick        small run, under a minute
    python benchmark.py --full         up to 10 million numbers (allow about 40 minutes)
    python benchmark.py --counts-only  the comparison counts of --full, without timing (a few minutes)
    python benchmark.py --plots-only   redraw the plots from results/benchmark_results.csv
"""
import argparse
import csv
import math
import random
import statistics
import time
from array import array
from pathlib import Path

from fast_counts import sort_and_count
from hybrid_sort import hybrid_merge_sort, merge_sort

RESULTS = Path(__file__).parent / "results"
FULL_SIZES = [1_000, 10_000, 100_000, 1_000_000, 5_000_000, 10_000_000]
FULL_THRESHOLDS = [1, 4, 8, 16, 24, 32, 48, 64, 96]
FIELDS = ["algorithm", "n", "S", "comparisons", "cpu_time_seconds", "is_sorted"]


def random_data(n, seed, largest=10_000_000):
    """n random integers in a compact array (a list of 10 million ints is heavy)."""
    rng = random.Random(seed)
    data = array("I")
    data.extend(rng.randint(1, largest) for _ in range(n))
    return data


def theory(n, S):
    """Approximate expected comparisons on random data: n log2(n/S) + nS/4."""
    return n * max(0.0, math.log2(n / S)) + n * S / 4


def run_case(data, algorithm, S, repeats):
    """Sort the same data `repeats` times and keep the median CPU time."""
    times = []
    for _ in range(repeats):
        a = array(data.typecode, data)  # a fresh copy, so every run gets the same input
        start = time.process_time()
        comparisons = merge_sort(a) if algorithm == "merge" else hybrid_merge_sort(a, S)
        times.append(time.process_time() - start)
    seconds = statistics.median(times)
    ordered = all(a[i] <= a[i + 1] for i in range(len(a) - 1))
    return {"algorithm": algorithm, "n": len(a), "S": S, "comparisons": comparisons,
            "cpu_time_seconds": round(seconds, 6), "is_sorted": ordered}


def run_experiment(sizes, thresholds, repeats, path):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for n in sizes:
            data = random_data(n, seed=2001 + n)
            for algorithm, S in [("hybrid", S) for S in thresholds] + [("merge", 0)]:
                row = run_case(data, algorithm, S, repeats)
                writer.writerow(row)
                f.flush()
                print(f"n={n:<11,} {algorithm:6s} S={S:<3} {row['cpu_time_seconds']:9.3f}s "
                      f"{row['comparisons']:>13,} comparisons")


def run_counts(sizes, thresholds, path):
    """Comparison counts only. Nothing is timed, because fast_counts.py is not the algorithm's speed."""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["algorithm", "n", "S", "comparisons"])
        for n in sizes:
            data = random_data(n, seed=2001 + n)
            for algorithm, S in [("hybrid", S) for S in thresholds] + [("merge", 0)]:
                comparisons = sort_and_count(data, max(S, 1))[1]
                writer.writerow([algorithm, n, S, comparisons])
                f.flush()
                print(f"n={n:<11,} {algorithm:6s} S={S:<3} {comparisons:>13,} comparisons")


def load(path):
    with open(path, newline="") as f:
        return [{"algorithm": r["algorithm"], "n": int(r["n"]), "S": int(r["S"]),
                 "comparisons": int(r["comparisons"]), "time": float(r["cpu_time_seconds"])}
                for r in csv.DictReader(f)]


def best_threshold(rows):
    """The S with the lowest average CPU time over all tested sizes."""
    times = {}
    for r in rows:
        if r["algorithm"] == "hybrid":
            times.setdefault(r["S"], []).append(r["time"])
    return min(times, key=lambda S: (sum(times[S]) / len(times[S]), S))


def make_plots(rows, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    hybrid = [r for r in rows if r["algorithm"] == "hybrid"]
    n_max = max(r["n"] for r in rows)
    merge_time = next(r["time"] for r in rows if r["algorithm"] == "merge" and r["n"] == n_max)
    S_best = best_threshold(rows)

    def finish(fig, ax, xlabel, ylabel, name):
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.grid(True, color="#D1D5DB", linewidth=0.7)
        ax.spines[["top", "right"]].set_visible(False)
        if ax.get_legend_handles_labels()[0]:
            ax.legend()
        fig.tight_layout()
        fig.savefig(out / name, dpi=150)
        plt.close(fig)

    at_max = sorted((r for r in hybrid if r["n"] == n_max), key=lambda r: r["S"])
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot([r["S"] for r in at_max], [r["time"] for r in at_max], "o-", color="#0F766E", label="Hybrid sort")
    ax.axhline(merge_time, ls="--", color="#D97706", label="Merge sort")
    finish(fig, ax, f"Threshold S   (n = {n_max:,})", "CPU time (s)", "time_vs_S.png")

    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot([r["S"] for r in at_max], [r["comparisons"] / 1e6 for r in at_max], "o-", color="#0F766E")
    finish(fig, ax, f"Threshold S   (n = {n_max:,})", "Key comparisons (millions)", "comparisons_vs_S.png")

    group = sorted((r for r in hybrid if r["S"] == S_best), key=lambda r: r["n"])
    ns = [r["n"] for r in group]
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.loglog(ns, [r["comparisons"] for r in group], "o-", color="#0F766E", label="Measured")
    ax.loglog(ns, [theory(n, S_best) for n in ns], "x--", color="#D97706", label="Theory: n log2(n/S) + nS/4")
    finish(fig, ax, f"Input size n   (S = {S_best})", "Key comparisons", "comparisons_vs_theory.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--full", action="store_true")
    mode.add_argument("--counts-only", action="store_true")
    mode.add_argument("--plots-only", action="store_true")
    parser.add_argument("--repeats", type=int, default=3, help="timing repeats; the median is kept")
    parser.add_argument("--out", type=Path, default=None, help="folder for the results")
    args = parser.parse_args()

    out = args.out or (RESULTS if args.plots_only else RESULTS.parent / "my_results")
    out.mkdir(parents=True, exist_ok=True)
    if args.counts_only:
        run_counts(FULL_SIZES, FULL_THRESHOLDS, out / "comparison_counts.csv")
        print(f"Results are in {out}")
        return
    path = out / "benchmark_results.csv"
    if args.quick:
        run_experiment([1_000, 5_000, 10_000, 50_000], [1, 4, 8, 16, 32, 64], args.repeats, path)
    elif args.full:
        run_experiment(FULL_SIZES, FULL_THRESHOLDS, args.repeats, path)
    rows = load(path)
    make_plots(rows, out)
    print(f"Fastest S on average: {best_threshold(rows)}. Results are in {out}")


if __name__ == "__main__":
    main()

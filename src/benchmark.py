"""
benchmark.py  (Phase 4 - Performance Testing)
--------------------------------------------
Measure how each major step scales as the input grows, check
correctness against trusted references, and save runtime charts.

Run:
    python src/benchmark.py
Outputs:
    results/benchmark_results.csv
    results/charts/*.png
"""

import csv
import math
import os
import random
import statistics
import sys
import time

import matplotlib
matplotlib.use("Agg")                       # draw to files, no window needed
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from data_loader import DEPOT, load_dataset  # noqa: E402
from graph import Graph, dijkstra            # noqa: E402
from knapsack import knapsack_01, plan_trip  # noqa: E402
from models import Parcel                    # noqa: E402
from routing import (brute_force_tour, build_distance_matrix,  # noqa: E402
                     nearest_neighbor_tour, tour_length, two_opt)
from sorting import insertion_sort, merge_sort, parcel_key, sort_parcels  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTS = os.path.join(ROOT, "results", "charts")
rng = random.Random(2026)
rows = []                                   # every measurement -> CSV

# Chart styling (validated categorical palette, recessive grid and axes)
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, AXIS = "#191919", "#666666", "#c2c2c2"
plt.rcParams.update({
    "figure.dpi": 130, "font.size": 10, "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#ececec", "grid.linewidth": 0.8,
    "axes.titlecolor": INK, "axes.titleweight": "bold", "legend.frameon": False,
    "lines.linewidth": 2, "lines.markersize": 6,
})


def timeit(fn, repeat=3):
    """Median wall-clock time of `fn()` in milliseconds."""
    times = []
    for _ in range(repeat):
        t = time.perf_counter()
        fn()
        times.append((time.perf_counter() - t) * 1000)
    return statistics.median(times)


def random_parcels(n):
    return [Parcel(f"P{i}", rng.randint(1, 15), rng.randint(1, 10),
                   rng.randint(1, 12), "D") for i in range(n)]


def random_graph(v, k=3):
    """Connected random road graph with ~k*v edges (same idea as generate_data)."""
    pts = {f"N{i}": (rng.uniform(0, 50), rng.uniform(0, 50)) for i in range(v)}
    ids = list(pts)
    g = Graph()
    for a in ids:
        g.add_node(a)
    for a, b in zip(ids, ids[1:]):
        g.add_edge(a, b, math.dist(pts[a], pts[b]))
    for a in ids:
        for b in rng.sample(ids, k):
            if a != b:
                g.add_edge(a, b, math.dist(pts[a], pts[b]))
    return g, pts


def line_chart(ax, xs, series, xlabel, ylabel, title, logy=False, legend_loc="upper left"):
    for label, ys, color, marker in series:
        ax.plot(xs[:len(ys)], ys, color=color, marker=marker, label=label)
        ax.annotate(label, (xs[len(ys) - 1], ys[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", color=INK, fontsize=9)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left")
    if logy:
        ax.set_yscale("log")
    if len(series) > 1:
        ax.legend(loc=legend_loc)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, name))
    plt.close(fig)
    print(f"  chart saved: results/charts/{name}")


# ---------------------------------------------------------------------------
def bench_sorting():
    print("\n[1] Sorting: merge sort vs insertion sort vs Python's sorted()")
    sizes = [100, 500, 1000, 2000, 5000, 10000, 20000]
    ms, ins, builtin = [], [], []
    for n in sizes:
        data = random_parcels(n)
        # Correctness: merge sort must match Python's built-in (Timsort).
        assert merge_sort(data, parcel_key) == sorted(data, key=parcel_key)
        ms.append(timeit(lambda: merge_sort(data, parcel_key)))
        builtin.append(timeit(lambda: sorted(data, key=parcel_key)))
        if n <= 5000:                       # O(n^2) gets too slow beyond this
            ins.append(timeit(lambda: insertion_sort(data, parcel_key), repeat=1))
        print(f"  n={n:>6}: merge {ms[-1]:9.2f} ms | insertion "
              f"{(f'{ins[-1]:9.2f}' if n <= 5000 else '      n/a')} ms | "
              f"sorted() {builtin[-1]:7.2f} ms")
        rows.append(["sorting", n, ms[-1], ins[-1] if n <= 5000 else "", builtin[-1]])
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    line_chart(ax, sizes, [("Insertion sort O(n²)", ins, ORANGE, "s"),
                           ("Merge sort O(n log n)", ms, BLUE, "o"),
                           ("Python sorted()", builtin, AQUA, "^")],
               "Number of parcels (n)", "Runtime (ms, log scale)",
               "Sorting parcels: runtime vs input size", logy=True,
               legend_loc="lower right")
    ax.set_xlim(0, sizes[-1] * 1.35)
    save(fig, "01_sorting_runtime.png")


def bench_knapsack():
    print("\n[2] 0/1 knapsack DP: runtime grows with n x W")
    ns = [25, 50, 100, 200, 400, 800]
    caps = [50, 100, 200, 400, 800]
    by_n = []
    for n in ns:
        items = random_parcels(n)
        w, v = [p.weight for p in items], [p.priority for p in items]
        by_n.append(timeit(lambda: knapsack_01(w, v, 100)))
        rows.append(["knapsack_vary_n(W=100)", n, by_n[-1], "", ""])
        print(f"  n={n:>4}, W=100 : {by_n[-1]:8.2f} ms")
    by_w = []
    items = random_parcels(200)
    w, v = [p.weight for p in items], [p.priority for p in items]
    for cap in caps:
        by_w.append(timeit(lambda: knapsack_01(w, v, cap)))
        rows.append(["knapsack_vary_W(n=200)", cap, by_w[-1], "", ""])
        print(f"  n= 200, W={cap:<4}: {by_w[-1]:8.2f} ms")
    # Correctness: compare DP with brute force on small random instances.
    from itertools import combinations
    for _ in range(30):
        items = random_parcels(10)
        w, v = [p.weight for p in items], [p.priority for p in items]
        best, chosen, _ = knapsack_01(w, v, 30)
        brute = max(sum(v[i] for i in c) for r in range(11)
                    for c in combinations(range(10), r) if sum(w[i] for i in c) <= 30)
        assert best == brute and sum(w[i] for i in chosen) <= 30
    print("  correctness: DP == brute force on 30 random instances of 10 parcels")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    line_chart(a1, ns, [("W = 100 kg", by_n, BLUE, "o")],
               "Number of parcels (n)", "Runtime (ms)", "Knapsack: vary n")
    line_chart(a2, caps, [("n = 200", by_w, BLUE, "o")],
               "Van capacity W (kg)", "", "Knapsack: vary W")
    a1.set_xlim(0, ns[-1] * 1.25)
    a2.set_xlim(0, caps[-1] * 1.25)
    save(fig, "02_knapsack_runtime.png")


def bench_dijkstra():
    print("\n[3] Dijkstra single-source shortest paths")
    sizes = [100, 250, 500, 1000, 2500, 5000, 10000]
    times = []
    for v in sizes:
        g, _ = random_graph(v)
        times.append(timeit(lambda: dijkstra(g, "N0")))
        rows.append(["dijkstra(V)", v, times[-1], g.edge_count(), ""])
        print(f"  V={v:>6}, E={g.edge_count():>6}: {times[-1]:8.2f} ms")
    # Correctness: compare with Bellman-Ford on a small graph.
    g, _ = random_graph(60)
    dist, _ = dijkstra(g, "N0")
    bf = {n: float("inf") for n in g.adj}
    bf["N0"] = 0
    for _ in range(len(bf) - 1):
        for u in g.adj:
            for x, w in g.adj[u].items():
                bf[x] = min(bf[x], bf[u] + w)
    assert all(abs(dist[n] - bf[n]) < 1e-9 for n in g.adj)
    print("  correctness: Dijkstra == Bellman-Ford on a 60-node graph")

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    line_chart(ax, sizes, [("Dijkstra (binary heap)", times, BLUE, "o")],
               "Number of locations (V), E ≈ 4V", "Runtime (ms)",
               "Dijkstra: runtime vs graph size  —  O((V+E) log V)")
    ax.set_xlim(0, sizes[-1] * 1.3)
    save(fig, "03_dijkstra_runtime.png")


def bench_tsp():
    print("\n[4] Route planning: nearest neighbour vs 2-opt vs exact")
    # 4a. Quality vs exact optimum on tiny instances
    ratios = []
    for _ in range(30):
        g, _ = random_graph(30)
        stops = ["N0"] + rng.sample([n for n in g.adj if n != "N0"], 7)
        m, _ = build_distance_matrix(g, stops)
        nn = tour_length(m, nearest_neighbor_tour(m, "N0"))
        opt = tour_length(m, brute_force_tour(m, "N0"))
        ratios.append(nn / opt)
    print(f"  8 stops, 30 trials: NN is on average {100 * (statistics.mean(ratios) - 1):.1f}% "
          f"above optimal (worst {100 * (max(ratios) - 1):.1f}%)")
    rows.append(["tsp_nn_vs_optimal(k=8)", 30, statistics.mean(ratios), max(ratios), ""])

    # 4b. Runtime and route length for growing number of stops
    ks = [10, 25, 50, 100, 200, 300]
    nn_t, opt_t, nn_len, opt_len = [], [], [], []
    for k in ks:
        g, _ = random_graph(max(400, k + 1))
        stops = ["N0"] + rng.sample([n for n in g.adj if n != "N0"], k)
        m, _ = build_distance_matrix(g, stops)
        nn_t.append(timeit(lambda: nearest_neighbor_tour(m, "N0")))
        tour = nearest_neighbor_tour(m, "N0")
        opt_t.append(timeit(lambda: two_opt(m, tour), repeat=1))
        nn_len.append(tour_length(m, tour))
        opt_len.append(tour_length(m, two_opt(m, tour)))
        saving = 100 * (1 - opt_len[-1] / nn_len[-1])
        print(f"  k={k:>4}: NN {nn_t[-1]:8.2f} ms, {nn_len[-1]:8.1f} km | "
              f"2-opt +{opt_t[-1]:9.2f} ms, {opt_len[-1]:8.1f} km ({saving:4.1f}% shorter)")
        rows.append(["tsp(k)", k, nn_t[-1], opt_t[-1], f"{nn_len[-1]:.1f}/{opt_len[-1]:.1f}"])

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.3))
    line_chart(a1, ks, [("2-opt (extra time)", opt_t, ORANGE, "s"),
                        ("Nearest neighbour", nn_t, BLUE, "o")],
               "Number of stops (k)", "Runtime (ms, log scale)",
               "Route planning: runtime", logy=True)
    line_chart(a2, ks, [("Nearest neighbour", nn_len, BLUE, "o"),
                        ("After 2-opt", opt_len, ORANGE, "s")],
               "Number of stops (k)", "Route length (km)", "Route planning: length")
    a1.set_xlim(0, ks[-1] * 1.45)
    a2.set_xlim(0, ks[-1] * 1.4)
    save(fig, "04_tsp_runtime_and_quality.png")


def bench_pipeline():
    print("\n[5] Full pipeline on the three datasets")
    cases = [("small", 30), ("medium", 60), ("large", 120)]
    steps = ["sort", "knapsack", "dijkstra", "tsp_nn"]
    results = {s: [] for s in steps}
    labels = []
    for name, cap in cases:
        parcels, graph = load_dataset(os.path.join(ROOT, "data", name))
        t = {}
        sp = None

        def s1():
            nonlocal sp
            sp = sort_parcels(parcels)
        t["sort"] = timeit(s1)
        sel = plan_trip(sp, cap)[0]
        t["knapsack"] = timeit(lambda: plan_trip(sp, cap))
        stops = [DEPOT] + sorted({p.destination for p in sel} - {DEPOT})
        t["dijkstra"] = timeit(lambda: build_distance_matrix(graph, stops))
        m, _ = build_distance_matrix(graph, stops)
        t["tsp_nn"] = timeit(lambda: nearest_neighbor_tour(m, DEPOT))
        for s in steps:
            results[s].append(t[s])
        labels.append(f"{name}\n{len(parcels)} parcels, {len(graph.nodes())} loc.\n"
                      f"{len(stops) - 1} stops, W={cap}")
        print(f"  {name:<7} " + "  ".join(f"{s}={t[s]:7.2f}ms" for s in steps))
        rows.append([f"pipeline_{name}", len(parcels), *[round(t[s], 4) for s in steps]])

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    colors = [BLUE, ORANGE, AQUA, YELLOW]
    names = ["Merge sort", "Knapsack DP", "Dijkstra (all stops)", "NN TSP"]
    x = range(len(labels))
    width = 0.18
    for i, s in enumerate(steps):
        xs = [xi + (i - 1.5) * (width + 0.02) for xi in x]
        ax.bar(xs, results[s], width=width, color=colors[i], label=names[i])
    ax.set_xticks(list(x), labels)
    ax.set_yscale("log")
    ax.set_ylabel("Runtime (ms, log scale)")
    ax.set_title("Runtime of each major step per dataset", loc="left")
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, -0.3))
    ax.grid(axis="x", visible=False)
    save(fig, "05_pipeline_step_comparison.png")


if __name__ == "__main__":
    os.makedirs(CHARTS, exist_ok=True)
    bench_sorting()
    bench_knapsack()
    bench_dijkstra()
    bench_tsp()
    bench_pipeline()
    with open(os.path.join(ROOT, "results", "benchmark_results.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["experiment", "size", "value_1", "value_2", "value_3", "value_4"])
        w.writerows(rows)
    print("\nAll correctness checks passed. Results in results/benchmark_results.csv")

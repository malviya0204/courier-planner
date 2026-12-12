"""
visualize_route.py  (Phase 5 - Demonstration)
--------------------------------------------
Draw the small customer graph and the planned delivery route.

Run:  python src/visualize_route.py
Saves results/charts/06_small_route_map.png
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from data_loader import DEPOT, load_dataset  # noqa: E402
from knapsack import plan_trip               # noqa: E402
from routing import (build_distance_matrix, nearest_neighbor_tour,  # noqa: E402
                     tour_length, two_opt)
from sorting import sort_parcels             # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Hand-placed map coordinates for the 10 locations of the small dataset
POS = {"D": (0, 0), "B": (2, 1), "A": (1, 3), "C": (4, 0), "E": (2, 6),
       "F": (5, 3), "G": (7, -1), "H": (5, 7), "I": (8, 3), "J": (10, 1)}


def draw(ax, graph, tour, title, color, length, stops):
    for u in graph.adj:                                # all roads, light grey
        for v, d in graph.adj[u].items():
            if u < v:
                (x1, y1), (x2, y2) = POS[u], POS[v]
                ax.plot([x1, x2], [y1, y2], color="#d6d6d6", lw=1.5, zorder=1)
                ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{d:g}", fontsize=7,
                        color="#666666", ha="center", va="center",
                        bbox=dict(fc="white", ec="none", pad=0.5), zorder=2)
    for i, (a, b) in enumerate(zip(tour, tour[1:]), 1):  # stop-to-stop legs
        ax.annotate("", xy=POS[b], xytext=POS[a], zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=2,
                                    shrinkA=11, shrinkB=11,
                                    connectionstyle="arc3,rad=0.12"))
    for n, (x, y) in POS.items():
        is_stop = n in stops
        ax.scatter(x, y, s=330, zorder=4,
                   color="#191919" if n == DEPOT else (color if is_stop else "white"),
                   edgecolor="#191919" if not is_stop else "white", linewidth=1.5)
        ax.text(x, y, n, ha="center", va="center", fontsize=9, zorder=5,
                color="white" if is_stop or n == DEPOT else "#191919", weight="bold")
    ax.set_title(f"{title}: {' → '.join(tour)}  ({length:g} km)",
                 loc="left", fontsize=10, weight="bold", pad=14)
    ax.set_aspect("equal")
    ax.axis("off")


if __name__ == "__main__":
    parcels, graph = load_dataset(os.path.join(ROOT, "data", "small"))
    selected = plan_trip(sort_parcels(parcels), 30)[0]
    stops = [DEPOT] + sorted({p.destination for p in selected})
    m, _ = build_distance_matrix(graph, stops)
    nn = nearest_neighbor_tour(m, DEPOT)
    opt = two_opt(m, nn)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.5), dpi=130)
    draw(a1, graph, nn, "Nearest neighbour", "#257de0", tour_length(m, nn), stops)
    draw(a2, graph, opt, "After 2-opt", "#f47230", tour_length(m, opt), stops)
    fig.text(0.01, 0.02, "Filled circles = stops on this trip; black = depot; "
             "arrows = stop-to-stop legs (each follows the Dijkstra shortest road path); "
             "numbers = road length in km", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    out = os.path.join(ROOT, "results", "charts", "06_small_route_map.png")
    fig.savefig(out)
    print("Saved", out)

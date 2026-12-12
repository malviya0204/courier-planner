"""
main.py - Intelligent Courier Planning System (end-to-end pipeline)
==================================================================

  parcels + map
       |
       v
  [1] Merge sort parcels by deadline, then priority     (Phase 2)
       |
       v
  [2] 0/1 knapsack DP picks the best load for one trip  (Phase 2)
       |
       v
  [3] Dijkstra from depot + every stop -> distance table (Phase 3)
       |
       v
  [4] Nearest-neighbour TSP orders the stops            (Phase 3)
       |
       v
  delivery route + total length + timing report

Usage:
    python src/main.py data/small --capacity 30
    python src/main.py data/large --capacity 120 --max-print 15
"""

import argparse
import time

from data_loader import DEPOT, load_dataset
from graph import dijkstra, reconstruct_path
from knapsack import format_dp_table, plan_trip
from routing import (brute_force_tour, build_distance_matrix, expand_route,
                     nearest_neighbor_tour, tour_length, two_opt)
from sorting import sort_parcels


def banner(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def show_list(items, limit):
    for x in items[:limit]:
        print("  " + str(x))
    if len(items) > limit:
        print(f"  ... ({len(items) - limit} more)")


def run(folder: str, capacity: int, max_print: int) -> dict:
    timings = {}

    # ---------------- Load ----------------
    parcels, graph = load_dataset(folder)
    banner(f"INPUT  ({folder})")
    print(f"Parcels: {len(parcels)}   Locations: {len(graph.nodes())}   "
          f"Roads: {graph.edge_count()}   Van capacity: {capacity} kg")
    show_list(parcels, max_print)
    if len(graph.nodes()) <= 15:
        print("\nCustomer graph (adjacency list, distances in km):")
        print(graph)

    # ---------------- [1] Sorting ----------------
    t = time.perf_counter()
    sorted_parcels = sort_parcels(parcels)
    timings["sort"] = time.perf_counter() - t
    banner("STEP 1 - PRIORITISED PARCEL LIST (merge sort: deadline asc, priority desc)")
    show_list(sorted_parcels, max_print)

    # ---------------- [2] Knapsack ----------------
    t = time.perf_counter()
    selected, left, best_value, dp = plan_trip(sorted_parcels, capacity)
    timings["knapsack"] = time.perf_counter() - t
    banner("STEP 2 - PACKING PLAN (0/1 knapsack, value = priority)")
    if len(sorted_parcels) <= 15:
        print("DP table  dp[i][w] = best value using first i parcels with limit w kg")
        print(format_dp_table(dp, sorted_parcels))
        print()
    load = sum(p.weight for p in selected)
    print(f"Selected {len(selected)} parcels | load {load}/{capacity} kg | "
          f"total priority value {best_value}")
    show_list(selected, max_print)
    print(f"\nLeft for next trip: {len(left)} parcels")
    show_list(left, min(max_print, 5))

    # ---------------- [3] Dijkstra ----------------
    stops = [DEPOT] + sorted({p.destination for p in selected} - {DEPOT})
    t = time.perf_counter()
    dist, prev = dijkstra(graph, DEPOT)
    matrix, paths = build_distance_matrix(graph, stops)
    timings["dijkstra"] = time.perf_counter() - t
    banner("STEP 3 - SHORTEST PATHS FROM DEPOT (Dijkstra)")
    for s in stops[1:max_print + 1]:
        path = " -> ".join(reconstruct_path(prev, DEPOT, s))
        print(f"  D -> {s:<5} {dist[s]:>6.1f} km   via {path}")
    if len(stops) - 1 > max_print:
        print(f"  ... ({len(stops) - 1 - max_print} more)")

    # ---------------- [4] TSP route ----------------
    t = time.perf_counter()
    tour = nearest_neighbor_tour(matrix, DEPOT)
    timings["tsp_nn"] = time.perf_counter() - t
    nn_len = tour_length(matrix, tour)
    banner("STEP 4 - DELIVERY ROUTE (nearest-neighbour TSP)")
    print("Stop order : " + " -> ".join(tour))
    full = expand_route(paths, tour)
    print("Road path  : " + " -> ".join(full) if len(full) <= 40
          else f"Road path  : {len(full)} road nodes (too long to print)")
    print("\nLeg-by-leg:")
    for i, (a, b) in enumerate(zip(tour, tour[1:]), 1):
        if i <= max_print or i == len(tour) - 1:
            print(f"  {i:>3}. {a:<5} -> {b:<5} {matrix[a][b]:>6.1f} km")
    print(f"TOTAL ROUTE LENGTH (nearest neighbour): {nn_len:.1f} km")

    # Quality check: compare with 2-opt and (for small cases) the exact optimum
    improved = two_opt(matrix, tour)
    opt_len = tour_length(matrix, improved)
    print(f"After 2-opt improvement              : {opt_len:.1f} km")
    if len(stops) <= 10:
        exact = brute_force_tour(matrix, DEPOT)
        ex_len = tour_length(matrix, exact)
        print(f"Exact optimum (brute force)          : {ex_len:.1f} km  "
              f"[{' -> '.join(exact)}]")
        print(f"Nearest-neighbour is {100 * (nn_len / ex_len - 1):.1f}% above optimal")

    banner("RUNTIME OF MAJOR STEPS")
    for k, v in timings.items():
        print(f"  {k:<10} {v * 1000:>9.3f} ms")
    return {"timings": timings, "route_km": nn_len, "selected": selected, "tour": tour}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Courier planning prototype")
    ap.add_argument("dataset", help="folder with parcels.csv, locations.csv, roads.csv")
    ap.add_argument("--capacity", type=int, default=30, help="van capacity in kg")
    ap.add_argument("--max-print", type=int, default=20, help="rows to print per list")
    args = ap.parse_args()
    run(args.dataset, args.capacity, args.max_print)

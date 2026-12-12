"""
routing.py  (Phase 3 - Route Maker)
----------------------------------
Build the delivery route for the parcels chosen by the knapsack step.

Steps
  1. Stops = depot + every distinct destination of the selected parcels.
  2. Run Dijkstra from every stop -> a stop-to-stop distance matrix
     (the "metric closure" of the road graph) plus the actual road paths.
  3. Nearest-Neighbour TSP heuristic: start at the depot, repeatedly
     drive to the closest unvisited stop, and finally return to the depot.
  4. Expand each hop into the real road path and add up the length.

Nearest-Neighbour is a greedy APPROXIMATION: it is fast, O(k^2) for k
stops, but not guaranteed optimal. For very small k we also provide a
brute-force exact solver so we can measure how far from optimal
the heuristic is, and a 2-opt improver as an optimisation suggestion.
"""

from itertools import permutations
from typing import Dict, List, Tuple

from graph import Graph, dijkstra, reconstruct_path

Matrix = Dict[str, Dict[str, float]]
Paths = Dict[str, Dict[str, List[str]]]


def build_distance_matrix(graph: Graph, stops: List[str]) -> Tuple[Matrix, Paths]:
    """Run Dijkstra from every stop; keep distances/paths between stops only."""
    matrix: Matrix = {}
    paths: Paths = {}
    for s in stops:
        dist, prev = dijkstra(graph, s)
        matrix[s] = {t: dist[t] for t in stops}
        paths[s] = {t: reconstruct_path(prev, s, t) for t in stops}
    return matrix, paths


def nearest_neighbor_tour(matrix: Matrix, depot: str) -> List[str]:
    """Greedy tour: always go to the closest stop not yet visited."""
    unvisited = set(matrix) - {depot}
    tour = [depot]
    current = depot
    while unvisited:
        # Tie-break on the stop id so the result is deterministic.
        nxt = min(unvisited, key=lambda s: (matrix[current][s], s))
        if matrix[current][nxt] == float("inf"):
            raise ValueError(f"Stop {nxt} is unreachable from {current}")
        tour.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    tour.append(depot)            # return to depot
    return tour


def tour_length(matrix: Matrix, tour: List[str]) -> float:
    return sum(matrix[a][b] for a, b in zip(tour, tour[1:]))


def two_opt(matrix: Matrix, tour: List[str]) -> List[str]:
    """Improve a tour by reversing segments while that shortens it (2-opt).

    Suggested optimisation from Phase 4; typically removes the
    "crossing" edges that nearest-neighbour leaves behind.
    """
    best = list(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                a, b, c, d = best[i - 1], best[i], best[j], best[j + 1]
                delta = (matrix[a][c] + matrix[b][d]) - (matrix[a][b] + matrix[c][d])
                if delta < -1e-9:
                    best[i:j + 1] = reversed(best[i:j + 1])
                    improved = True
    return best


def brute_force_tour(matrix: Matrix, depot: str) -> List[str]:
    """Exact TSP by trying every order. O(k!) - only for k <= 9 stops."""
    others = [s for s in matrix if s != depot]
    if len(others) > 9:
        raise ValueError("Brute force is only practical for <= 9 stops")
    best_tour, best_len = None, float("inf")
    for perm in permutations(others):
        t = [depot, *perm, depot]
        length = tour_length(matrix, t)
        if length < best_len:
            best_tour, best_len = t, length
    return best_tour


def expand_route(paths: Paths, tour: List[str]) -> List[str]:
    """Turn a stop-level tour into the full road-level path."""
    full = [tour[0]]
    for a, b in zip(tour, tour[1:]):
        full.extend(paths[a][b][1:])   # skip first node: it's already in `full`
    return full

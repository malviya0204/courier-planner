"""
Unit tests for every algorithm. Run from the project root:
    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from graph import Graph, dijkstra, reconstruct_path          # noqa: E402
from knapsack import knapsack_01, plan_trip                   # noqa: E402
from models import Parcel                                     # noqa: E402
from routing import (brute_force_tour, build_distance_matrix,  # noqa: E402
                     expand_route, nearest_neighbor_tour, tour_length, two_opt)
from sorting import insertion_sort, merge_sort, sort_parcels  # noqa: E402


class TestSorting(unittest.TestCase):
    def test_merge_sort_numbers(self):
        data = [5, 2, 9, 1, 5, 6, 0, -3]
        self.assertEqual(merge_sort(data), sorted(data))

    def test_empty_and_single(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([7]), [7])

    def test_insertion_matches_merge(self):
        data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]
        self.assertEqual(insertion_sort(data), merge_sort(data))

    def test_parcel_order_deadline_then_priority(self):
        ps = [Parcel("A", 1, 3, 5, "X"), Parcel("B", 1, 9, 5, "X"),
              Parcel("C", 1, 1, 2, "X")]
        self.assertEqual([p.parcel_id for p in sort_parcels(ps)], ["C", "B", "A"])

    def test_stability(self):
        pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        out = merge_sort(pairs, key=lambda x: x[0])
        self.assertEqual(out, [(0, "b"), (0, "d"), (1, "a"), (1, "c")])


class TestKnapsack(unittest.TestCase):
    def test_textbook_example(self):
        # Classic example: best is items 1+2 (weights 20+30, value 220).
        best, chosen, _ = knapsack_01([10, 20, 30], [60, 100, 120], 50)
        self.assertEqual(best, 220)
        self.assertEqual(chosen, [1, 2])

    def test_nothing_fits(self):
        best, chosen, _ = knapsack_01([10, 20], [5, 6], 5)
        self.assertEqual((best, chosen), (0, []))

    def test_zero_capacity(self):
        self.assertEqual(knapsack_01([1], [1], 0)[0], 0)

    def test_plan_trip_respects_capacity(self):
        ps = [Parcel(f"P{i}", w, v, 1, "X") for i, (w, v) in
              enumerate([(5, 8), (8, 6), (3, 9), (10, 4)])]
        sel, left, best, _ = plan_trip(ps, 12)
        self.assertLessEqual(sum(p.weight for p in sel), 12)
        self.assertEqual(best, sum(p.priority for p in sel))
        self.assertEqual(len(sel) + len(left), len(ps))


def sample_graph():
    g = Graph()
    for u, v, d in [("D", "A", 4), ("D", "B", 1), ("B", "A", 2),
                    ("A", "C", 5), ("B", "C", 8), ("C", "E", 3)]:
        g.add_edge(u, v, d)
    g.add_node("Z")                       # isolated node
    return g


class TestDijkstra(unittest.TestCase):
    def test_distances(self):
        dist, _ = dijkstra(sample_graph(), "D")
        self.assertEqual(dist["A"], 3)    # D-B-A beats D-A
        self.assertEqual(dist["C"], 8)    # D-B-A-C
        self.assertEqual(dist["E"], 11)
        self.assertEqual(dist["Z"], float("inf"))

    def test_path(self):
        _, prev = dijkstra(sample_graph(), "D")
        self.assertEqual(reconstruct_path(prev, "D", "C"), ["D", "B", "A", "C"])
        self.assertEqual(reconstruct_path(prev, "D", "Z"), [])
        self.assertEqual(reconstruct_path(prev, "D", "D"), ["D"])


class TestRouting(unittest.TestCase):
    def setUp(self):
        self.g = sample_graph()
        self.m, self.paths = build_distance_matrix(self.g, ["D", "A", "C", "E"])

    def test_tour_visits_every_stop_once(self):
        tour = nearest_neighbor_tour(self.m, "D")
        self.assertEqual(tour[0], "D")
        self.assertEqual(tour[-1], "D")
        self.assertEqual(sorted(tour[1:-1]), ["A", "C", "E"])

    def test_nn_never_beats_optimum(self):
        nn = tour_length(self.m, nearest_neighbor_tour(self.m, "D"))
        opt = tour_length(self.m, brute_force_tour(self.m, "D"))
        self.assertGreaterEqual(nn, opt)

    def test_two_opt_never_worse(self):
        tour = nearest_neighbor_tour(self.m, "D")
        self.assertLessEqual(tour_length(self.m, two_opt(self.m, tour)),
                             tour_length(self.m, tour))

    def test_expand_route_is_connected(self):
        full = expand_route(self.paths, nearest_neighbor_tour(self.m, "D"))
        for a, b in zip(full, full[1:]):
            self.assertIn(b, self.g.adj[a])


if __name__ == "__main__":
    unittest.main()

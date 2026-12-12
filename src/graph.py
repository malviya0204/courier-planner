"""
graph.py  (Phase 3 - Graph Processing)
-------------------------------------
Customer graph and Dijkstra's shortest-path algorithm.

Representation: adjacency list (dict of dicts)
    graph.adj["D"] = {"A": 4.0, "B": 2.5}
means there is a road from D to A of length 4 km and from D to B of
length 2.5 km. Roads are two-way (undirected), so add_edge stores both
directions. An adjacency list uses O(V + E) memory, which is ideal for
sparse road networks.
"""

import heapq
from typing import Dict, List, Tuple


class Graph:
    def __init__(self):
        self.adj: Dict[str, Dict[str, float]] = {}
        self.names: Dict[str, str] = {}

    def add_node(self, node_id: str, name: str = "") -> None:
        self.adj.setdefault(node_id, {})
        self.names[node_id] = name or node_id

    def add_edge(self, u: str, v: str, distance: float) -> None:
        """Add an undirected road. If a road already exists, keep the shorter one."""
        self.add_node(u, self.names.get(u, ""))
        self.add_node(v, self.names.get(v, ""))
        if distance < self.adj[u].get(v, float("inf")):
            self.adj[u][v] = distance
            self.adj[v][u] = distance

    def nodes(self) -> List[str]:
        return list(self.adj.keys())

    def edge_count(self) -> int:
        return sum(len(n) for n in self.adj.values()) // 2

    def __str__(self) -> str:
        lines = []
        for u in sorted(self.adj):
            nbrs = ", ".join(f"{v}({d:g})" for v, d in sorted(self.adj[u].items()))
            lines.append(f"  {u:<4} {self.names[u]:<18} -> {nbrs}")
        return "\n".join(lines)


def dijkstra(graph: Graph, source: str) -> Tuple[Dict[str, float], Dict[str, str]]:
    """Single-source shortest paths (all edge weights must be >= 0).

    Uses a binary min-heap (heapq) as the priority queue.
    Complexity: O((V + E) log V).

    Returns
    -------
    dist : dist[v] = length of the shortest path source -> v (inf if unreachable)
    prev : prev[v] = node before v on that shortest path (for path rebuilding)
    """
    dist = {node: float("inf") for node in graph.adj}
    prev: Dict[str, str] = {}
    dist[source] = 0.0
    heap = [(0.0, source)]
    visited = set()

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:          # stale heap entry, a shorter one was processed
            continue
        visited.add(u)
        for v, w in graph.adj[u].items():
            new_d = d + w
            if new_d < dist[v]:   # relaxation step
                dist[v] = new_d
                prev[v] = u
                heapq.heappush(heap, (new_d, v))
    return dist, prev


def reconstruct_path(prev: Dict[str, str], source: str, target: str) -> List[str]:
    """Follow `prev` pointers back from target to source."""
    if source == target:
        return [source]
    if target not in prev:
        return []                 # unreachable
    path = [target]
    while path[-1] != source:
        path.append(prev[path[-1]])
    path.reverse()
    return path

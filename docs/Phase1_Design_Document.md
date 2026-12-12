# Phase 1: Courier Problem Design and Planning

**Project:** Intelligent Courier Planning System
**Language:** Python 3.8+ (standard library, plus matplotlib for charts only)

---

## 1. Problem statement

A courier company has a depot with a list of parcels waiting to go out and one van with a
limited carrying capacity. For each delivery trip the system must decide:

1. **Which parcels are most urgent?** Order parcels by delivery deadline and priority.
2. **Which parcels go on this trip?** The van cannot carry everything, so choose the set of
   parcels that gives the most total priority value without going over the weight limit.
3. **How do we get to each customer?** Find the shortest road path between any two locations.
4. **In what order do we visit the customers?** Find a short round trip that starts at the
   depot, visits every customer on this trip once, and comes back.

The output is a prioritised parcel list, a packing plan, the shortest paths, and a delivery
route with its total length in km.

## 2. Data design

### 2.1 Parcel attributes (`data/<set>/parcels.csv`)

| Field | Type | Meaning | Used by |
|---|---|---|---|
| `parcel_id` | text | Unique label, e.g. `P01` | All steps (tie-break in sorting) |
| `weight` | integer, kg | Parcel weight. **Must be an integer** so it can index the DP table | Knapsack (weight) |
| `priority` | integer 1–10 | Importance (10 = most urgent/valuable) | Sorting (2nd key), knapsack (value) |
| `deadline` | integer, hours | Latest delivery time after the shift starts | Sorting (1st key) |
| `destination` | location id | Where the parcel goes | Routing |

### 2.2 Delivery points (`locations.csv`)

| Field | Meaning |
|---|---|
| `location_id` | Node id. The depot is always `D` |
| `name` | Human-readable place name |

### 2.3 Graph format (`roads.csv`)

Each row is an **undirected, weighted edge**: `from,to,distance_km`. Distances must be
non-negative (a requirement of Dijkstra's algorithm).

In memory the graph is an **adjacency list** (a dictionary of dictionaries):

```python
graph.adj = {
    "D": {"A": 4, "B": 2, "C": 7},
    "A": {"D": 4, "B": 1, "E": 5},
    ...
}
```

An adjacency list was chosen over an adjacency matrix because road networks are **sparse**:
each location connects to only a few others. The list uses O(V + E) memory, while a matrix
needs O(V²), and Dijkstra only needs to loop over a node's actual neighbours.

### 2.4 Data validation

`data_loader.validate()` rejects bad input before any algorithm runs: missing depot,
duplicate parcel ids, non-positive weights, priority outside 1–10, unknown destinations,
and negative road lengths.

## 3. Algorithm selection

| Sub-problem | Algorithm chosen | Complexity | Why this algorithm |
|---|---|---|---|
| Prioritise parcels | **Merge sort** on key (deadline ↑, priority ↓, id ↑) | O(n log n) time, O(n) space | Guaranteed O(n log n) even in the worst case (quick sort can fall to O(n²)). **Stable**, so equal parcels keep their input order. Simple to trace by hand. |
| Fill the van | **0/1 knapsack, dynamic programming** | O(n·W) time and space | Each parcel is either taken whole or not (0/1). Greedy by value/weight ratio is **not** optimal for 0/1 knapsack; DP is exact. W (capacity in kg) is small, so n·W is cheap. |
| Shortest road paths | **Dijkstra** with a binary heap (`heapq`) | O((V + E) log V) | All road lengths are non-negative, so Dijkstra is correct and faster than Bellman-Ford (O(V·E)). |
| Order of stops | **Nearest-neighbour TSP heuristic** | O(k²) for k stops | TSP is NP-hard; the exact solution needs O(k!) or O(k²·2ᵏ) time. Nearest neighbour is a fast greedy **approximation** that gives a reasonable route. |
| Route improvement (extra) | **2-opt** local search | O(k²) per pass | Removes crossing legs left by nearest neighbour. Used in Phase 4 as an optimisation. |
| Quality check (extra) | **Brute force** over all orders | O(k!) | Only for ≤ 9 stops, to measure how far nearest neighbour is from the true optimum. |

## 4. How the parts work together

```
          parcels.csv                  locations.csv + roads.csv
               |                                  |
               v                                  v
   +-----------------------+            +-------------------+
   | 1. MERGE SORT         |            |  Build adjacency  |
   | key = (deadline,      |            |  list graph       |
   |        -priority, id) |            +-------------------+
   +-----------------------+                      |
               | prioritised list                 |
               v                                  |
   +-----------------------+                      |
   | 2. 0/1 KNAPSACK DP    |                      |
   | weight = kg           |                      |
   | value  = priority     |                      |
   | limit  = van capacity |                      |
   +-----------------------+                      |
               | parcels for THIS trip            |
               v                                  v
   stops = {depot} + destinations   --->  +-------------------------+
                                          | 3. DIJKSTRA from every  |
                                          | stop -> k x k distance  |
                                          | table + road paths      |
                                          +-------------------------+
                                                      |
                                                      v
                                          +-------------------------+
                                          | 4. NEAREST-NEIGHBOUR    |
                                          | TSP: start at D, go to  |
                                          | closest unvisited stop, |
                                          | return to D             |
                                          +-------------------------+
                                                      |
                                                      v
                          route order + full road path + total km
```

**Why Dijkstra feeds the TSP step:** the stops are usually not directly connected by a road.
Running Dijkstra from each stop turns the road map into a complete "stop-to-stop" distance
table (the *metric closure*). Nearest neighbour then works on this table, and each chosen
leg is expanded back into its real road path for the driver.

**Parcels left behind** by the knapsack step stay in the queue for the next trip. Running
the pipeline again on the remaining parcels plans trip 2, and so on.

## 5. Route-planning logic (worked on the small dataset)

1. Knapsack picks 7 parcels going to A, C, E, G, H, I and J.
2. Dijkstra from D gives, for example, D→A = 3 km via D–B–A (shorter than the direct 4 km road).
3. Nearest neighbour from D: closest is A (3 km); from A the closest unvisited is C (4 km);
   then G, I, H, E, and finally J, then back to D.
4. Total = 46 km. The exact optimum for these 7 stops is 34 km, so nearest neighbour is
   35% longer here. This is a good example of why it is called an *approximation*, and it
   motivates the 2-opt improvement in Phase 4.

## 6. Assumptions

* One van, one trip at a time; capacity is measured in whole kilograms.
* Roads are two-way and their length does not change during the trip.
* The value of a parcel for packing is its priority score. Deadlines are used for
  ordering only (see the improvement ideas in the final report).
* Several parcels for the same destination are delivered in one stop.

## 7. Module plan

| File | Responsibility |
|---|---|
| `src/models.py` | `Parcel` and `Location` data classes |
| `src/data_loader.py` | Read and validate CSV files |
| `src/sorting.py` | Merge sort (+ insertion sort baseline) |
| `src/knapsack.py` | 0/1 knapsack DP, backtracking, DP table printer |
| `src/graph.py` | Adjacency-list graph, Dijkstra, path reconstruction |
| `src/routing.py` | Distance table, nearest neighbour, 2-opt, brute force |
| `src/main.py` | Runs the full pipeline and prints the output trace |
| `src/benchmark.py` | Phase 4 timings, correctness checks, charts |
| `src/generate_data.py` | Generates larger reproducible datasets |
| `src/visualize_route.py` | Draws the route on a map for the demo |
| `tests/test_algorithms.py` | Unit tests |

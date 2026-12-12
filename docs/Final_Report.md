# Final Report: Intelligent Courier Planning System

*Capstone project report. Covers Phases 2 to 5. The Phase 1 design is in
[Phase1_Design_Document.md](Phase1_Design_Document.md).*

---

## Contents
1. [System summary](#1-system-summary)
2. [Phase 2: Package prioritisation and box filling](#2-phase-2-package-prioritisation-and-box-filling)
3. [Phase 3: Route maker and graph processing](#3-phase-3-route-maker-and-graph-processing)
4. [Phase 4: Performance testing and optimisation](#4-phase-4-performance-testing-and-optimisation)
5. [Phase 5: Demonstration and result explanation](#5-phase-5-demonstration-and-result-explanation)
6. [Conclusion](#6-conclusion)

---

## 1. System summary

Given parcels (weight, priority, deadline, destination) and a road map, the prototype:

| Step | Algorithm | Output |
|---|---|---|
| 1 | Merge sort | Parcels ordered by deadline, then priority |
| 2 | 0/1 knapsack (DP) | The best set of parcels for one trip |
| 3 | Dijkstra | Shortest road path between every pair of stops |
| 4 | Nearest-neighbour TSP | Order of stops, full road path, total length |
| + | 2-opt, brute force | Route improvement and quality check |

Three datasets are included:

| Dataset | Parcels | Locations | Roads | Van capacity used |
|---|---|---|---|---|
| `data/small` (hand-made) | 12 | 10 | 16 | 30 kg |
| `data/medium` (generated, seed 7) | 100 | 40 | 112 | 60 kg |
| `data/large` (generated, seed 11) | 1000 | 300 | 857 | 120 kg |

Command: `python src/main.py data/small --capacity 30`. The full outputs are in
`results/traces/run_small.txt`, `run_medium.txt` and `run_large.txt`.

---

## 2. Phase 2: Package prioritisation and box filling

### 2.1 Sorting

**Key:** `(deadline ascending, priority descending, parcel_id ascending)`. A parcel due
sooner always comes first; among parcels with the same deadline, the more important one
comes first.

**Algorithm:** merge sort (`src/sorting.py`). It splits the list in half, sorts each half
recursively, and merges the two sorted halves. The merge uses `<=` so that equal keys are
taken from the left half first, which makes the sort **stable**.

Output for the small dataset:

```
STEP 1 - PRIORITISED PARCEL LIST (merge sort: deadline asc, priority desc)
  P06   w= 4kg  prio=10  deadline= 2h  -> G
  P02   w= 8kg  prio= 6  deadline= 2h  -> B
  P09   w= 7kg  prio= 8  deadline= 3h  -> J
  P03   w= 3kg  prio= 9  deadline= 4h  -> C
  P01   w= 5kg  prio= 8  deadline= 4h  -> A
  P11   w= 3kg  prio= 6  deadline= 5h  -> E
  P12   w= 6kg  prio= 9  deadline= 6h  -> H
  P05   w= 6kg  prio= 7  deadline= 6h  -> F
  P08   w= 2kg  prio= 3  deadline= 6h  -> I
  P04   w=10kg  prio= 4  deadline= 8h  -> E
  P07   w=12kg  prio= 5  deadline=10h  -> H
  P10   w= 9kg  prio= 2  deadline=12h  -> A
```

Check: P06 and P02 share the 2 h deadline, and P06 (priority 10) comes before P02
(priority 6). P12, P05 and P08 share 6 h and are ordered 9, 7, 3. ✔

### 2.2 Box filling with 0/1 knapsack

* **Capacity W:** 30 kg. **Weight:** parcel weight. **Value:** parcel priority.
* `dp[i][w]` = best total priority using only the first *i* parcels with a limit of *w* kg.
* `dp[i][w] = max(dp[i-1][w], dp[i-1][w - weight_i] + value_i)` when parcel *i* fits.
* The chosen parcels are found by **backtracking**: start at `dp[n][W]` and move up a row;
  whenever the value changes, that parcel was taken and its weight is subtracted from *w*.

```
STEP 2 - PACKING PLAN (0/1 knapsack, value = priority)
DP table  dp[i][w] = best value using first i parcels with limit w kg
item\w    0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16  17  18  19  20  21  22  23  24  25  26  27  28  29  30
-----------------------------------------------------------------------------------------------------------------------------------
  -       0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
P06       0   0   0   0  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10  10
P02       0   0   0   0  10  10  10  10  10  10  10  10  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16  16
P09       0   0   0   0  10  10  10  10  10  10  10  18  18  18  18  18  18  18  18  24  24  24  24  24  24  24  24  24  24  24  24
P03       0   0   0   9  10  10  10  19  19  19  19  19  19  19  27  27  27  27  27  27  27  27  33  33  33  33  33  33  33  33  33
P01       0   0   0   9  10  10  10  19  19  19  19  19  27  27  27  27  27  27  27  35  35  35  35  35  35  35  35  41  41  41  41
P11       0   0   0   9  10  10  15  19  19  19  25  25  27  27  27  33  33  33  33  35  35  35  41  41  41  41  41  41  41  41  47
P12       0   0   0   9  10  10  15  19  19  19  25  25  27  28  28  33  34  34  36  36  36  42  42  42  42  44  44  44  50  50  50
P05       0   0   0   9  10  10  15  19  19  19  25  25  27  28  28  33  34  34  36  36  36  42  42  42  43  44  44  49  50  50  50
P08       0   0   3   9  10  12  15  19  19  22  25  25  28  28  30  33  34  36  37  37  39  42  42  45  45  45  46  49  50  52  53
P04       0   0   3   9  10  12  15  19  19  22  25  25  28  28  30  33  34  36  37  37  39  42  42  45  45  45  46  49  50  52  53
P07       0   0   3   9  10  12  15  19  19  22  25  25  28  28  30  33  34  36  37  37  39  42  42  45  45  45  46  49  50  52  53
P10       0   0   3   9  10  12  15  19  19  22  25  25  28  28  30  33  34  36  37  37  39  42  42  45  45  45  46  49  50  52  53
Selected 7 parcels | load 30/30 kg | total priority value 53
  P06   w= 4kg  prio=10  deadline= 2h  -> G
  P09   w= 7kg  prio= 8  deadline= 3h  -> J
  P03   w= 3kg  prio= 9  deadline= 4h  -> C
  P01   w= 5kg  prio= 8  deadline= 4h  -> A
  P11   w= 3kg  prio= 6  deadline= 5h  -> E
  P12   w= 6kg  prio= 9  deadline= 6h  -> H
  P08   w= 2kg  prio= 3  deadline= 6h  -> I
Left for next trip: 5 parcels
  P02   w= 8kg  prio= 6  deadline= 2h  -> B
  P05   w= 6kg  prio= 7  deadline= 6h  -> F
  P04   w=10kg  prio= 4  deadline= 8h  -> E
  P07   w=12kg  prio= 5  deadline=10h  -> H
  P10   w= 9kg  prio= 2  deadline=12h  -> A
```

**Reading the table:** the answer is the bottom-right cell, **53**. Backtracking from it:
row P10 = row P07 = row P04 = 53 (not taken); row P08 (53) differs from row P05 (50), so
P08 is taken and w becomes 28; and so on up the table. Selected weight is exactly 30 kg.

**Observation:** P02 (deadline 2 h) was left behind because its value per kg
(6/8) is low. The knapsack maximises priority, not urgency. See improvement idea 1 in
section 4.6.

---

## 3. Phase 3: Route maker and graph processing

### 3.1 Graph representation

Adjacency list, undirected, distances in km (from `run_small.txt`):

```
  A    Sector 21 Market   -> B(1), D(4), E(5)
  B    City Hospital      -> A(1), C(3), D(2), F(6)
  C    Railway Colony     -> B(3), D(7), F(2), G(4)
  D    Central Depot      -> A(4), B(2), C(7)
  E    Tech Park          -> A(5), F(3), H(4)
  F    Green Valley Apts  -> B(6), C(2), E(3), I(5)
  G    Old Town Square    -> C(4), I(2), J(6)
  H    University Gate    -> E(4), I(3)
  I    Lake View Villas   -> F(5), G(2), H(3), J(4)
  J    Industrial Area    -> G(6), I(4)
```

### 3.2 Dijkstra shortest paths

```
STEP 3 - SHORTEST PATHS FROM DEPOT (Dijkstra)
  D -> A        3.0 km   via D -> B -> A
  D -> C        5.0 km   via D -> B -> C
  D -> E        8.0 km   via D -> B -> A -> E
  D -> G        9.0 km   via D -> B -> C -> G
  D -> H       12.0 km   via D -> B -> A -> E -> H
  D -> I       11.0 km   via D -> B -> C -> G -> I
  D -> J       15.0 km   via D -> B -> C -> G -> J
```

Note that D→A is 3 km via B, even though there is a direct 4 km road. This shows
Dijkstra's **relaxation** step finding a shorter indirect path.

### 3.3 Nearest-neighbour route and route length

```
STEP 4 - DELIVERY ROUTE (nearest-neighbour TSP)
Stop order : D -> A -> C -> G -> I -> H -> E -> J -> D
Road path  : D -> B -> A -> B -> C -> G -> I -> H -> E -> H -> I -> J -> G -> C -> B -> D
Leg-by-leg:
    1. D     -> A        3.0 km
    2. A     -> C        4.0 km
    3. C     -> G        4.0 km
    4. G     -> I        2.0 km
    5. I     -> H        3.0 km
    6. H     -> E        4.0 km
    7. E     -> J       11.0 km
    8. J     -> D       15.0 km
TOTAL ROUTE LENGTH (nearest neighbour): 46.0 km
After 2-opt improvement              : 34.0 km
Exact optimum (brute force)          : 34.0 km  [D -> A -> E -> H -> I -> J -> G -> C -> D]
Nearest-neighbour is 35.3% above optimal
```

The route visits all 7 stops once and returns to the depot. Each leg uses the Dijkstra
shortest road path, so the road path passes through B and other non-stop nodes. The total
length is **46 km**.

![Route map](../results/charts/06_small_route_map.png)

*Left: nearest neighbour. Its last two legs (E→J, then J→D) cross the whole map because
J was the only stop left. Right: 2-opt reverses the middle of the tour and removes that
problem, giving the exact optimum of 34 km.*

---

## 4. Phase 4: Performance testing and optimisation

All timings come from `python src/benchmark.py` (median of 3 runs, Python 3.13 on a
Linux machine). The raw numbers are in `results/benchmark_results.csv` and
`results/traces/benchmark_output.txt`. **Absolute times will differ on other computers;
the growth trends are what matters.**

### 4.1 Correctness evidence

| Test | Result |
|---|---|
| 15 unit tests (`python -m unittest discover -s tests -v`) | All pass (`results/traces/unit_tests.txt`) |
| Merge sort output vs Python `sorted()` at every benchmark size | Identical |
| Knapsack DP vs brute force (all 2¹⁰ subsets), 30 random cases | Identical best value |
| Dijkstra vs Bellman-Ford, 60-node random graph | Identical distances |
| Nearest neighbour vs exact optimum, 30 random cases of 8 stops | NN never shorter than optimum |

### 4.2 Sorting

![Sorting runtime](../results/charts/01_sorting_runtime.png)

```
[1] Sorting: merge sort vs insertion sort vs Python's sorted()
  n=   100: merge      0.12 ms | insertion      0.25 ms | sorted()    0.01 ms
  n=   500: merge      0.78 ms | insertion      5.55 ms | sorted()    0.10 ms
  n=  1000: merge      1.74 ms | insertion     20.41 ms | sorted()    0.21 ms
  n=  2000: merge      3.75 ms | insertion     85.28 ms | sorted()    0.45 ms
  n=  5000: merge     10.57 ms | insertion    533.41 ms | sorted()    1.41 ms
  n= 10000: merge     23.59 ms | insertion       n/a ms | sorted()    3.31 ms
  n= 20000: merge     51.61 ms | insertion       n/a ms | sorted()    8.04 ms
```

From 1,000 to 5,000 parcels (5×), insertion sort became about 26× slower (quadratic),
while merge sort became about 6× slower (n log n). Python's built-in `sorted()` (Timsort,
written in C) is about 7× faster than our merge sort with the same complexity class: the
difference is the constant factor, not the algorithm.

### 4.3 Knapsack DP

![Knapsack runtime](../results/charts/02_knapsack_runtime.png)

```
[2] 0/1 knapsack DP: runtime grows with n x W
  n=  25, W=100 :     0.19 ms
  n=  50, W=100 :     0.35 ms
  n= 100, W=100 :     0.69 ms
  n= 200, W=100 :     1.31 ms
  n= 400, W=100 :     2.66 ms
  n= 800, W=100 :     5.51 ms
  n= 200, W=50  :     0.63 ms
  n= 200, W=100 :     1.28 ms
  n= 200, W=200 :     2.68 ms
  n= 200, W=400 :     6.15 ms
  n= 200, W=800 :    14.70 ms
  correctness: DP == brute force on 30 random instances of 10 parcels
```

Runtime grows **linearly in n** (fixed W) and **linearly in W** (fixed n), confirming
O(n·W). Doubling either one roughly doubles the time.

### 4.4 Dijkstra

![Dijkstra runtime](../results/charts/03_dijkstra_runtime.png)

```
[3] Dijkstra single-source shortest paths
  V=   100, E=   387:     0.11 ms
  V=   250, E=   985:     0.23 ms
  V=   500, E=  1983:     0.50 ms
  V=  1000, E=  3986:     1.13 ms
  V=  2500, E=  9983:     3.39 ms
  V=  5000, E= 19988:     9.32 ms
  V= 10000, E= 39986:    27.25 ms
  correctness: Dijkstra == Bellman-Ford on a 60-node graph
```

Growth is slightly faster than linear, as expected for O((V+E) log V). A 10,000-location
map is solved in well under a tenth of a second.

### 4.5 Route planning: nearest neighbour vs 2-opt

![TSP runtime and quality](../results/charts/04_tsp_runtime_and_quality.png)

```
[4] Route planning: nearest neighbour vs 2-opt vs exact
  8 stops, 30 trials: NN is on average 5.0% above optimal (worst 16.7%)
  k=  10: NN     0.01 ms,    500.3 km | 2-opt +     0.04 ms,    460.0 km ( 8.1% shorter)
  k=  25: NN     0.04 ms,   1011.4 km | 2-opt +     0.15 ms,    954.8 km ( 5.6% shorter)
  k=  50: NN     0.10 ms,   1849.8 km | 2-opt +     0.93 ms,   1741.0 km ( 5.9% shorter)
  k= 100: NN     0.39 ms,   2818.5 km | 2-opt +     5.87 ms,   2655.1 km ( 5.8% shorter)
  k= 200: NN     2.28 ms,   4480.4 km | 2-opt +    19.32 ms,   4183.7 km ( 6.6% shorter)
  k= 300: NN     5.62 ms,   6251.1 km | 2-opt +    84.95 ms,   5758.6 km ( 7.9% shorter)
```

Nearest neighbour is very fast but on average 5% longer than optimal (and up to 35% on
the small dataset). 2-opt costs 10–15× more time but shortens routes by 6–8% at every size.

### 4.6 Comparison of major steps

![Pipeline step comparison](../results/charts/05_pipeline_step_comparison.png)

```
[5] Full pipeline on the three datasets
  small   sort=   0.01ms  knapsack=   0.03ms  dijkstra=   0.06ms  tsp_nn=   0.00ms
  medium  sort=   0.11ms  knapsack=   0.38ms  dijkstra=   0.72ms  tsp_nn=   0.02ms
  large   sort=   1.73ms  knapsack=   8.58ms  dijkstra=  27.37ms  tsp_nn=   0.22ms
```

On the large dataset **Dijkstra is the most expensive step**, because it runs once per stop
(76 runs over a 300-node map). Knapsack is second. Sorting and nearest neighbour are
negligible.

### 4.7 Optimisation suggestions

| # | Suggestion | Expected benefit |
|---|---|---|
| 1 | **Deadline-aware value.** Use `value = priority × urgency_factor` (e.g. higher for deadline ≤ 3 h), or force parcels that would otherwise miss their deadline into the trip. | Urgent parcels such as P02 are no longer left behind. |
| 2 | **Apply 2-opt after nearest neighbour** (already implemented in `routing.two_opt`). | 6–8% shorter routes in our tests; 26% on the small dataset (46 → 34 km). |
| 3 | **Stop Dijkstra early / cache results.** Stop once all stops are settled, and reuse shortest-path trees between trips because the map does not change. | Reduces the most expensive step. |
| 4 | **Space-optimised knapsack.** Keep only one row of size W+1 (iterate *w* downwards). Memory falls from O(n·W) to O(W); keep a small bit-table if the item list is needed. | Large capacities fit in memory. |
| 5 | **Scale weights.** If weights are in grams, divide by a common factor (e.g. 100 g) before the DP. | Smaller W means a proportionally faster DP. |
| 6 | **Use built-ins in production.** Python's `sorted()` was ~7× faster than hand-written merge sort. | Faster sorting; the hand-written version remains for learning. |
| 7 | **Time windows and multiple vans.** Extend to a vehicle routing problem with time windows (VRPTW). | More realistic planning. |

---

## 5. Phase 5: Demonstration and result explanation

### 5.1 How to run the demonstration

```bash
pip install -r requirements.txt
python src/main.py data/small --capacity 30                   # full trace, with DP table
python src/main.py data/large --capacity 120 --max-print 10   # larger input
python src/visualize_route.py                                 # route map image
python src/benchmark.py                                       # Phase 4 timings + charts
python -m unittest discover -s tests -v                       # unit tests
```

### 5.2 Final result on the small dataset

| Item | Result |
|---|---|
| Parcels on trip 1 | P06, P09, P03, P01, P11, P12, P08 (7 of 12) |
| Load | 30 / 30 kg |
| Total priority value | 53 (the maximum possible) |
| Stops | A, C, E, G, H, I, J |
| Nearest-neighbour route | D → A → C → G → I → H → E → J → D |
| Route length | **46 km** (2-opt: 34 km, exact optimum: 34 km) |
| Left for trip 2 | P02, P05, P04, P07, P10 |

### 5.3 Larger inputs

| Dataset | Parcels selected | Load | Stops | NN route | After 2-opt |
|---|---|---|---|---|---|
| medium (W = 60) | 21 of 100 | 60 kg | 17 | 259.7 km | 250.6 km |
| large (W = 120) | 86 of 1000 | 120 kg | 75 | 725.4 km | 623.0 km |

All three runs finish in well under one second.

---

## 6. Conclusion

The prototype combines four algorithm families into one working pipeline: **sorting**
(merge sort) to prioritise, **dynamic programming** (0/1 knapsack) to pack, **graph
algorithms** (Dijkstra) to find shortest paths, and an **approximation** (nearest-neighbour
TSP) to order the stops. Tests confirm that every exact algorithm matches an independent
reference, and the benchmarks confirm the expected complexities. The main limitations are
that packing ignores deadlines and that nearest neighbour can be noticeably worse than
optimal; both have practical fixes listed in section 4.7, and 2-opt is already included.

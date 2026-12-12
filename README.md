# Intelligent Courier Planning System

A Python prototype that takes a list of parcels and delivery points and produces:

1. a **prioritised parcel list** (merge sort by deadline, then priority),
2. an **optimal packing plan** for one van trip (0/1 knapsack, dynamic programming),
3. **shortest road paths** between customers (Dijkstra's algorithm), and
4. an **ordered delivery route** with its total length (nearest-neighbour TSP approximation,
   with optional 2-opt improvement).

## Quick start

Requires Python 3.8 or newer. Only the charts need an extra package.

```bash
pip install -r requirements.txt            # installs matplotlib (charts only)

python src/main.py data/small --capacity 30                  # main demo
python src/main.py data/large --capacity 120 --max-print 10  # larger input
python src/benchmark.py                                      # Phase 4 timings + charts
python src/visualize_route.py                                # route map image
python -m unittest discover -s tests -v                      # unit tests
```

On Windows, use `py` instead of `python` if needed. Run every command from this folder.

## Folder structure

```
courier_planner/
├── README.md
├── requirements.txt
├── data/
│   ├── small/      12 parcels, 10 locations (hand-made, easy to check by hand)
│   ├── medium/     100 parcels, 40 locations (generated)
│   └── large/      1000 parcels, 300 locations (generated)
│       each has parcels.csv, locations.csv, roads.csv
├── src/
│   ├── models.py           Parcel and Location data classes
│   ├── data_loader.py      CSV reading and input validation
│   ├── sorting.py          merge sort (+ insertion sort for comparison)
│   ├── knapsack.py         0/1 knapsack DP, backtracking, DP-table printer
│   ├── graph.py            adjacency-list graph, Dijkstra, path rebuild
│   ├── routing.py          distance table, nearest neighbour, 2-opt, brute force
│   ├── main.py             full pipeline with printed output trace
│   ├── benchmark.py        runtime experiments, correctness checks, charts
│   ├── generate_data.py    reproducible random datasets
│   └── visualize_route.py  draws the route on a map
├── tests/
│   └── test_algorithms.py  15 unit tests
├── docs/
│   ├── Phase1_Design_Document.md
│   └── Final_Report.md     Phases 2-5 with output traces and charts
└── results/
    ├── benchmark_results.csv
    ├── charts/             runtime charts (PNG) and route map
    └── traces/             saved console output of every run
```

## Input format

`parcels.csv`

```
parcel_id,weight,priority,deadline,destination
P01,5,8,4,A
```

* `weight`: whole kilograms (integer, required by the DP table)
* `priority`: 1 (low) to 10 (urgent), used as the knapsack value
* `deadline`: hours from the start of the shift
* `destination`: a `location_id` from `locations.csv`

`locations.csv`: `location_id,name`. The depot must have id `D`.

`roads.csv`: `from,to,distance_km`. Roads are two-way and lengths must be non-negative.

Make a new dataset of any size with:

```bash
python src/generate_data.py data/my_test 500 100 1   # 500 parcels, 100 locations, seed 1
```

## Algorithms and complexity

| Step | Algorithm | Time complexity |
|---|---|---|
| Prioritise | Merge sort | O(n log n) |
| Pack one trip | 0/1 knapsack DP | O(n · W) |
| Shortest paths | Dijkstra with a binary heap | O((V + E) log V) per source |
| Route order | Nearest-neighbour TSP | O(k²) |
| Route improvement | 2-opt | O(k²) per pass |

## Example result (small dataset, 30 kg van)

* 7 parcels selected, 30/30 kg, total priority 53
* Route: D → A → C → G → I → H → E → J → D = **46 km**
* After 2-opt: 34 km (equal to the exact optimum)

## Where each phase is covered

| Phase | Evidence |
|---|---|
| 1. Design and planning | `docs/Phase1_Design_Document.md` |
| 2. Prioritisation and box filling | `src/sorting.py`, `src/knapsack.py`; DP table in `results/traces/run_small.txt`; report §2 |
| 3. Route maker and graph processing | `src/graph.py`, `src/routing.py`; report §3; `results/charts/06_small_route_map.png` |
| 4. Performance testing | `src/benchmark.py`, `results/charts/01-05`, `results/benchmark_results.csv`, `tests/`; report §4 |
| 5. Final report and demo | `docs/Final_Report.md`, `results/traces/`, this README |

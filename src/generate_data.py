"""
generate_data.py
----------------
Create random but reproducible (fixed seed) datasets for testing at
larger input sizes.

Locations are random points on a 50 km x 50 km map. Each location is
joined by road to its 3 nearest neighbours, and a chain through all
locations guarantees the graph is connected. Road length = straight-line
distance x 1.2 (roads are never perfectly straight).

Usage:
    python src/generate_data.py <out_folder> <num_parcels> <num_locations> [seed]
"""

import csv
import math
import os
import random
import sys


def generate(out_dir: str, n_parcels: int, n_locations: int, seed: int = 42) -> None:
    rng = random.Random(seed)
    os.makedirs(out_dir, exist_ok=True)

    ids = ["D"] + [f"L{i:03d}" for i in range(1, n_locations)]
    pts = {lid: (rng.uniform(0, 50), rng.uniform(0, 50)) for lid in ids}

    def road(a, b):
        (x1, y1), (x2, y2) = pts[a], pts[b]
        return round(math.hypot(x1 - x2, y1 - y2) * 1.2, 1) or 0.1

    edges = {}
    for a in ids:                                   # 3 nearest neighbours
        nearest = sorted((x for x in ids if x != a), key=lambda b: road(a, b))[:3]
        for b in nearest:
            edges[tuple(sorted((a, b)))] = road(a, b)
    for a, b in zip(ids, ids[1:]):                  # connectivity chain
        edges.setdefault(tuple(sorted((a, b))), road(a, b))

    with open(os.path.join(out_dir, "locations.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["location_id", "name"])
        w.writerow(["D", "Central Depot"])
        for lid in ids[1:]:
            w.writerow([lid, f"Customer {lid}"])

    with open(os.path.join(out_dir, "roads.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["from", "to", "distance_km"])
        for (a, b), d in sorted(edges.items()):
            w.writerow([a, b, d])

    with open(os.path.join(out_dir, "parcels.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parcel_id", "weight", "priority", "deadline", "destination"])
        width = len(str(n_parcels))
        for i in range(1, n_parcels + 1):
            w.writerow([f"P{i:0{width}d}", rng.randint(1, 15), rng.randint(1, 10),
                        rng.randint(1, 12), rng.choice(ids[1:])])


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    generate(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]),
             int(sys.argv[4]) if len(sys.argv) > 4 else 42)
    print(f"Dataset written to {sys.argv[1]}")

"""
data_loader.py
--------------
Read a dataset folder containing three CSV files:

  parcels.csv    parcel_id,weight,priority,deadline,destination
  locations.csv  location_id,name
  roads.csv      from,to,distance_km

The depot is always the location with id "D".
"""

import csv
import os
from typing import List, Tuple

from graph import Graph
from models import Parcel

DEPOT = "D"


def load_parcels(path: str) -> List[Parcel]:
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(
                parcel_id=row["parcel_id"].strip(),
                weight=int(row["weight"]),
                priority=int(row["priority"]),
                deadline=int(row["deadline"]),
                destination=row["destination"].strip(),
            ))
    return parcels


def load_graph(locations_path: str, roads_path: str) -> Graph:
    g = Graph()
    with open(locations_path, newline="") as f:
        for row in csv.DictReader(f):
            g.add_node(row["location_id"].strip(), row["name"].strip())
    with open(roads_path, newline="") as f:
        for row in csv.DictReader(f):
            g.add_edge(row["from"].strip(), row["to"].strip(), float(row["distance_km"]))
    return g


def load_dataset(folder: str) -> Tuple[List[Parcel], Graph]:
    parcels = load_parcels(os.path.join(folder, "parcels.csv"))
    graph = load_graph(os.path.join(folder, "locations.csv"),
                       os.path.join(folder, "roads.csv"))
    validate(parcels, graph)
    return parcels, graph


def validate(parcels: List[Parcel], graph: Graph) -> None:
    """Fail early with a clear message if the input is inconsistent."""
    if DEPOT not in graph.adj:
        raise ValueError(f"Depot '{DEPOT}' missing from locations.csv")
    seen = set()
    for p in parcels:
        if p.parcel_id in seen:
            raise ValueError(f"Duplicate parcel id {p.parcel_id}")
        seen.add(p.parcel_id)
        if p.weight <= 0:
            raise ValueError(f"{p.parcel_id}: weight must be a positive integer")
        if not 1 <= p.priority <= 10:
            raise ValueError(f"{p.parcel_id}: priority must be 1..10")
        if p.destination not in graph.adj:
            raise ValueError(f"{p.parcel_id}: unknown destination {p.destination}")
    for u, nbrs in graph.adj.items():
        for v, d in nbrs.items():
            if d < 0:
                raise ValueError(f"Negative road length {u}-{v} (Dijkstra needs >= 0)")

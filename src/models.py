"""
models.py
---------
Data classes that describe the courier-planning problem.

A Parcel is something we must deliver. A Location is a node in the
customer graph (the depot or a customer address). Roads between
locations are stored separately as weighted edges (see graph.py).
"""

from dataclasses import dataclass


@dataclass
class Parcel:
    """One parcel waiting at the depot.

    Attributes
    ----------
    parcel_id   : unique label, e.g. "P01"
    weight      : weight in whole kilograms (integer, needed by the DP table)
    priority    : importance score 1 (low) .. 10 (urgent); used as the
                  "value" in the knapsack problem
    deadline    : latest delivery time, in hours from the start of the shift
    destination : id of the Location where the parcel must go
    """
    parcel_id: str
    weight: int
    priority: int
    deadline: int
    destination: str

    def __str__(self) -> str:
        return (f"{self.parcel_id:<5} w={self.weight:>2}kg  prio={self.priority:>2}  "
                f"deadline={self.deadline:>2}h  -> {self.destination}")


@dataclass
class Location:
    """One node in the customer graph."""
    location_id: str
    name: str

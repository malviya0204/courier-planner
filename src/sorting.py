"""
sorting.py  (Phase 2 - Package Prioritization)
---------------------------------------------
Sort parcels so that the most time-critical ones come first.

Sort key: earliest deadline first; when two parcels share a deadline,
the one with the HIGHER priority comes first; remaining ties are broken
by parcel id so the output is deterministic.

Why Merge Sort?
  * Guaranteed O(n log n) in the best, average and worst case
    (Quick Sort can degrade to O(n^2)).
  * Stable: parcels that compare equal keep their input order.
  * Easy to explain and trace by hand.

Insertion Sort is included only as a baseline for the performance
comparison in Phase 4 (it is O(n^2)).
"""

from typing import Callable, List, TypeVar

T = TypeVar("T")


def parcel_key(parcel):
    """Sort key: (deadline ascending, priority descending, id ascending)."""
    return (parcel.deadline, -parcel.priority, parcel.parcel_id)


def merge_sort(items: List[T], key: Callable[[T], object] = lambda x: x) -> List[T]:
    """Return a NEW list containing `items` sorted by `key` (stable).

    Divide: split the list in half.
    Conquer: recursively sort each half.
    Combine: merge the two sorted halves.
    """
    if len(items) <= 1:                      # base case: already sorted
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left: List[T], right: List[T], key) -> List[T]:
    """Merge two sorted lists into one sorted list."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # "<=" (not "<") keeps the sort stable: on a tie, take from the left.
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    # One of the halves is exhausted; copy the rest of the other.
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items: List[T], key: Callable[[T], object] = lambda x: x) -> List[T]:
    """Baseline O(n^2) sort, used only for comparison in benchmarks."""
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        current_key = key(current)
        j = i - 1
        # Shift larger elements one place to the right.
        while j >= 0 and key(result[j]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def sort_parcels(parcels):
    """Sort parcels by deadline then priority using merge sort."""
    return merge_sort(parcels, key=parcel_key)

"""
knapsack.py  (Phase 2 - Box Filling)
-----------------------------------
Choose which parcels go on ONE delivery trip.

Problem (0/1 knapsack):
  The van can carry at most `capacity` kg. Every parcel has an integer
  weight and a value (its priority score). Each parcel is either taken
  whole or left behind. Maximise the total value without exceeding the
  capacity.

Dynamic Programming solution:
  dp[i][w] = best total value using only the first i parcels with a
             weight limit of w.

  Recurrence:
    dp[0][w] = 0
    dp[i][w] = dp[i-1][w]                                 if weight_i > w
             = max(dp[i-1][w],                            (skip parcel i)
                   dp[i-1][w - weight_i] + value_i)       (take parcel i)

  Answer = dp[n][capacity]. We then walk the table backwards to find
  which parcels were taken.

Complexity: O(n * W) time and O(n * W) space, where W = capacity.
(This is "pseudo-polynomial": it depends on the numeric value of W.)
"""

from typing import List, Tuple


def knapsack_01(weights: List[int], values: List[int], capacity: int
                ) -> Tuple[int, List[int], List[List[int]]]:
    """Solve 0/1 knapsack.

    Returns
    -------
    best_value : maximum achievable total value
    chosen     : indices (0-based) of the selected items, in input order
    dp         : the full DP table (returned so it can be printed as evidence)
    """
    n = len(weights)
    # (n+1) x (capacity+1) table filled with zeros.
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                       # option 1: skip
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val        # option 2: take

    # Backtrack: if the value changed between row i-1 and row i,
    # then item i-1 must have been taken.
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def plan_trip(sorted_parcels, capacity: int):
    """Apply knapsack to the (already sorted) parcel list.

    Returns (selected_parcels, left_behind, total_value, dp_table).
    Selected parcels keep their deadline order.
    """
    weights = [p.weight for p in sorted_parcels]
    values = [p.priority for p in sorted_parcels]
    best, chosen_idx, dp = knapsack_01(weights, values, capacity)
    chosen_set = set(chosen_idx)
    selected = [p for i, p in enumerate(sorted_parcels) if i in chosen_set]
    left = [p for i, p in enumerate(sorted_parcels) if i not in chosen_set]
    return selected, left, best, dp


def format_dp_table(dp, parcels, max_cols: int = 31) -> str:
    """Pretty-print the DP table (truncated to `max_cols` columns)."""
    cols = min(len(dp[0]), max_cols)
    header = "item\\w " + "".join(f"{w:>4}" for w in range(cols))
    lines = [header, "-" * len(header)]
    for i, row in enumerate(dp):
        label = "  -   " if i == 0 else f"{parcels[i - 1].parcel_id:<6}"
        lines.append(label + " " + "".join(f"{v:>4}" for v in row[:cols]))
    if len(dp[0]) > max_cols:
        lines.append(f"(table truncated: showing w = 0..{cols - 1} of 0..{len(dp[0]) - 1})")
    return "\n".join(lines)

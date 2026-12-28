"""Unbounded knapsack by dynamic programming.

There are n types of object with weights w and profits p, and an unlimited supply
of each. P(C) is the largest profit that fits in a knapsack of capacity C:

    P(c) = 0                                            if nothing fits
    P(c) = max over i with w[i] <= c of p[i] + P(c - w[i])   otherwise
"""
from dataclasses import dataclass

NO_ITEM = -1


def knapsack_recursive(C, w, p):
    """Plain recursion: exponential time."""
    best = 0
    for wi, pi in zip(w, p):
        if wi <= C:
            best = max(best, pi + knapsack_recursive(C - wi, w, p))
    return best


def knapsack_top_down(C, w, p):
    """Memoised. Returns (P(C), number of distinct subproblems)."""
    memo = {}

    def solve(c):
        if c in memo:
            return memo[c]
        best = 0
        for wi, pi in zip(w, p):
            if wi <= c:
                best = max(best, pi + solve(c - wi))
        memo[c] = best
        return best

    return solve(C), len(memo)


def subproblem_graph(C, w):
    """Subproblems reachable from P(C), and calls (from, to, object)."""
    seen = {C}
    stack = [C]
    edges = []
    while stack:
        c = stack.pop()
        for i, wi in enumerate(w):
            if wi <= c:
                edges.append((c, c - wi, i))
                if c - wi not in seen:
                    seen.add(c - wi)
                    stack.append(c - wi)
    return sorted(seen, reverse=True), sorted(edges, reverse=True)


@dataclass
class DPResult:
    """P[c] is the best profit for capacity c; choice[c] is the last object added."""
    C: int
    P: list
    choice: list
    evaluations: int


def knapsack_bottom_up(C, w, p):
    """Bottom-up DP: time O(nC), space O(C)."""
    P = [0] * (C + 1)
    choice = [NO_ITEM] * (C + 1)
    evaluations = 0
    for c in range(1, C + 1):
        best = 0
        arg = NO_ITEM
        for i in range(len(w)):
            wi = w[i]
            if wi <= c:
                evaluations += 1
                cand = p[i] + P[c - wi]
                if cand > best:
                    best = cand
                    arg = i
        P[c] = best
        choice[c] = arg
    return DPResult(C, P, choice, evaluations)


def reconstruct(res, w):
    """Returns (count of each object, steps taken, unused capacity)."""
    counts = [0] * len(w)
    steps = []
    c = res.C
    while c > 0 and res.choice[c] != NO_ITEM:
        i = res.choice[c]
        steps.append((c, i))
        counts[i] += 1
        c -= w[i]
    return counts, steps, c

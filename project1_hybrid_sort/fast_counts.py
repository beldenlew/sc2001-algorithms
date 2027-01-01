"""The comparison counts of hybrid_sort.py, worked out without making each comparison.

The sorted result and the counts are identical. The running time is not that of the
algorithm, so use this for comparison counts only, never for CPU time.

Merge: it stops when one half is used up, and the rest is copied without comparing.
    comparisons = elements merged - elements left over
Insertion sort: a key is compared with every larger element before it, plus one more
that ends the loop, unless the key goes to the very front.

A binary search finds both the leftovers and the key's position.
"""
from bisect import bisect_left, bisect_right


def _insertion_sort(piece):
    done = piece[:1]
    comparisons = 0
    for i in range(1, len(piece)):
        key = piece[i]
        place = bisect_right(done, key)
        comparisons += i - place + (place > 0)
        done.insert(place, key)
    return done, comparisons


def _merge(left, right):
    if left[-1] <= right[-1]:           # the left half runs out first
        left_over = len(right) - bisect_left(right, left[-1])
    else:
        left_over = len(left) - bisect_right(left, right[-1])
    merged = left + right
    merged.sort()                       # finds the two sorted runs and merges them in C
    return merged, len(merged) - left_over


def _sort(piece, S):
    if len(piece) <= 1:
        return piece, 0
    if len(piece) <= S:
        return _insertion_sort(piece)
    middle = (len(piece) + 1) // 2      # the same split as hybrid_sort.py
    left, left_comparisons = _sort(piece[:middle], S)
    right, right_comparisons = _sort(piece[middle:], S)
    merged, comparisons = _merge(left, right)
    return merged, left_comparisons + right_comparisons + comparisons


def sort_and_count(data, S=1):
    """Return (sorted list, key comparisons) of hybrid_merge_sort(data, S).

    S = 1 gives the counts of ordinary merge sort. `data` itself is not changed.
    """
    if S < 1:
        raise ValueError("S must be at least 1")
    return _sort(list(data), S)

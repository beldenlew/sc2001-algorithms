"""Hybrid merge sort + insertion sort, with key-comparison counting.

Merge sort is fast on large inputs, but its recursion is wasteful on tiny ones.
The hybrid stops splitting once a subarray has S elements or fewer and lets
insertion sort finish it.
"""
from array import array


def _empty_like(a):
    """Working space of the same type as `a` (list or array)."""
    if isinstance(a, array):
        return array(a.typecode, [0]) * len(a)
    return [0] * len(a)


def insertion_sort(a, left, right):
    """Sort a[left..right] in place. Returns the number of key comparisons."""
    comparisons = 0
    for i in range(left + 1, right + 1):
        key = a[i]
        j = i - 1
        while j >= left:
            comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = key
    return comparisons


def merge(a, aux, left, mid, right):
    """Merge the sorted halves a[left..mid] and a[mid+1..right]. Returns key comparisons."""
    i, j, k = left, mid + 1, left
    comparisons = 0
    while i <= mid and j <= right:
        comparisons += 1
        if a[i] <= a[j]:
            aux[k] = a[i]
            i += 1
        else:
            aux[k] = a[j]
            j += 1
        k += 1
    while i <= mid:
        aux[k] = a[i]
        i += 1
        k += 1
    while j <= right:
        aux[k] = a[j]
        j += 1
        k += 1
    for k in range(left, right + 1):
        a[k] = aux[k]
    return comparisons


def _hybrid_merge_sort(a, aux, left, right, S):
    size = right - left + 1
    if size <= 1:
        return 0
    if size <= S:                       # small subarray: insertion sort
        return insertion_sort(a, left, right)
    mid = (left + right) // 2
    comparisons = _hybrid_merge_sort(a, aux, left, mid, S)
    comparisons += _hybrid_merge_sort(a, aux, mid + 1, right, S)
    comparisons += merge(a, aux, left, mid, right)
    return comparisons


def hybrid_merge_sort(a, S):
    """Merge sort that hands subarrays of size <= S to insertion sort.

    Sorts `a` (a list or an array) in place and returns the key comparisons.
    """
    if S < 1:
        raise ValueError("S must be at least 1")
    if len(a) <= 1:
        return 0
    return _hybrid_merge_sort(a, _empty_like(a), 0, len(a) - 1, S)


def _merge_sort(a, aux, left, right):
    if left >= right:
        return 0
    mid = (left + right) // 2
    comparisons = _merge_sort(a, aux, left, mid)
    comparisons += _merge_sort(a, aux, mid + 1, right)
    comparisons += merge(a, aux, left, mid, right)
    return comparisons


def merge_sort(a):
    """Ordinary merge sort, the baseline. Returns the number of key comparisons."""
    if len(a) <= 1:
        return 0
    return _merge_sort(a, _empty_like(a), 0, len(a) - 1)

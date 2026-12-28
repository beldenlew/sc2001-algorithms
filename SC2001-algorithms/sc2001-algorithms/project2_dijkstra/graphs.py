"""Test graphs for the Dijkstra experiments. Edges are (from, to, weight) tuples."""
import random


def _encode_pair(u, v, n):
    """Map an ordered pair (u, v) with u != v to a unique number in [0, n(n-1))."""
    return u * (n - 1) + (v if v < u else v - 1)


def _decode_pair(k, n):
    u, r = divmod(k, n - 1)
    return u, (r if r < u else r + 1)


def random_graph(n, m, seed, max_weight=100):
    """Directed graph with exactly m distinct edges, every vertex reachable from 0.

    A random tree rooted at 0 guarantees reachability, then the remaining edges
    are drawn uniformly from the pairs that are left.
    """
    max_edges = n * (n - 1)
    if n < 2 or not n - 1 <= m <= max_edges:
        raise ValueError(f"need n >= 2 and n-1 <= m <= n(n-1), got n={n}, m={m}")
    rng = random.Random(seed)
    order = list(range(1, n))
    rng.shuffle(order)
    order = [0] + order
    chosen = {_encode_pair(order[rng.randrange(i)], order[i], n) for i in range(1, n)}
    if m == max_edges:
        chosen = set(range(max_edges))
    while len(chosen) < m:
        need = m - len(chosen)
        for k in rng.sample(range(max_edges), min(max_edges, need + n - 1)):
            chosen.add(k)
            if len(chosen) == m:
                break
    return [(*_decode_pair(k, n), rng.randint(1, max_weight)) for k in sorted(chosen)]


def adversarial_graph(k):
    """The heap's worst case: 2k+1 vertices, k + k^2 edges, and every edge improves a distance."""
    M = k + 1
    edges = [(0, i, i) for i in range(1, k + 1)]
    for i in range(1, k + 1):
        for j in range(1, k + 1):
            edges.append((i, k + j, M * (k - i) + (k - j) + M - i))
    return edges

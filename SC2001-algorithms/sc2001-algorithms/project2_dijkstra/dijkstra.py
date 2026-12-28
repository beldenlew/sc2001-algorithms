"""Dijkstra's shortest paths, written two ways.

(a) adjacency matrix + unsorted array as the priority queue:  O(V^2)
(b) adjacency lists + binary min-heap with decrease-key:      O((V + E) log V)

Both versions count their own operations so theory can be checked against practice.
"""
from dataclasses import dataclass

INF = float("inf")
NO_EDGE = 0  # matrix cell meaning "no edge"; real weights are >= 1


@dataclass
class DijkstraResult:
    """Distances, parents and the operation counts used in the analysis.
    """
    dist: list
    parent: list
    pq_comparisons: int
    relax_comparisons: int
    edge_probes: int
    decrease_keys: int


def build_adjacency_matrix(n, edges):
    """n x n matrix where matrix[u][v] is the weight of edge u -> v, or 0 for no edge."""
    matrix = [[NO_EDGE] * n for _ in range(n)]
    for u, v, w in edges:
        if w <= 0:
            raise ValueError("edge weights must be >= 1 (0 means no edge)")
        matrix[u][v] = w
    return matrix


def build_adjacency_lists(n, edges):
    """adj[u] is the list of (v, weight) pairs for the edges leaving u."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    return adj


class ArrayPriorityQueue:
    """Unsorted array: decrease_key O(1), extract_min O(size)."""

    def __init__(self, n, source):
        self.key = [INF] * n
        self.key[source] = 0
        self.items = list(range(n))
        self.comparisons = 0

    def extract_min(self):
        items, key = self.items, self.key
        size = len(items)
        self.comparisons += size - 1
        best_i = 0
        best_k = key[items[0]]
        for i in range(1, size):
            k = key[items[i]]
            if k < best_k:
                best_i, best_k = i, k
        v = items[best_i]
        items[best_i] = items[-1]
        items.pop()
        return v, best_k

    def decrease_key(self, v, new_key):
        self.key[v] = new_key


class MinHeap:
    """Binary min-heap; pos[v] is where v sits. Both operations O(log V)."""

    def __init__(self, n, source):
        self.key = [INF] * n
        self.key[source] = 0
        self.heap = [source] + [v for v in range(n) if v != source]
        self.pos = [0] * n
        for i, v in enumerate(self.heap):
            self.pos[v] = i
        self.comparisons = 0

    def __len__(self):
        return len(self.heap)

    def _sift_up(self, i):
        heap, key, pos = self.heap, self.key, self.pos
        v = heap[i]
        kv = key[v]
        comps = 0
        while i > 0:
            p = (i - 1) >> 1
            pv = heap[p]
            comps += 1
            if kv < key[pv]:
                heap[i] = pv
                pos[pv] = i
                i = p
            else:
                break
        heap[i] = v
        pos[v] = i
        self.comparisons += comps

    def _sift_down(self, i):
        heap, key, pos = self.heap, self.key, self.pos
        n = len(heap)
        v = heap[i]
        kv = key[v]
        comps = 0
        while True:
            c = 2 * i + 1
            if c >= n:
                break
            if c + 1 < n:               # choose the smaller child
                comps += 1
                if key[heap[c + 1]] < key[heap[c]]:
                    c += 1
            cv = heap[c]
            comps += 1
            if key[cv] < kv:
                heap[i] = cv
                pos[cv] = i
                i = c
            else:
                break
        heap[i] = v
        pos[v] = i
        self.comparisons += comps

    def extract_min(self):
        heap = self.heap
        top = heap[0]
        top_key = self.key[top]
        last = heap.pop()
        if heap:                        # last leaf goes to the root, then down
            heap[0] = last
            self.pos[last] = 0
            self._sift_down(0)
        self.pos[top] = -1
        return top, top_key

    def decrease_key(self, v, new_key):
        self.key[v] = new_key
        self._sift_up(self.pos[v])


def dijkstra_matrix_array(matrix, source=0):
    """Version (a): adjacency matrix + unsorted array. O(V^2)."""
    n = len(matrix)
    dist = [INF] * n
    parent = [-1] * n
    dist[source] = 0
    pq = ArrayPriorityQueue(n, source)
    relax_comparisons = edge_probes = decrease_keys = 0
    while pq.items:
        u, du = pq.extract_min()
        if du == INF:                   # everything left is unreachable
            break
        edge_probes += n
        for v, w in enumerate(matrix[u]):
            if w:
                relax_comparisons += 1
                nd = du + w
                if nd < dist[v]:        # relaxation
                    dist[v] = nd
                    parent[v] = u
                    pq.decrease_key(v, nd)
                    decrease_keys += 1
    return DijkstraResult(dist, parent, pq.comparisons, relax_comparisons,
                          edge_probes, decrease_keys)


def dijkstra_list_heap(adj, source=0):
    """Version (b): adjacency lists + binary min-heap. O((V + E) log V)."""
    n = len(adj)
    dist = [INF] * n
    parent = [-1] * n
    dist[source] = 0
    heap = MinHeap(n, source)
    relax_comparisons = edge_probes = decrease_keys = 0
    while len(heap):
        u, du = heap.extract_min()
        if du == INF:
            break
        neighbours = adj[u]
        edge_probes += len(neighbours)
        relax_comparisons += len(neighbours)
        for v, w in neighbours:
            nd = du + w
            if nd < dist[v]:            # relaxation
                dist[v] = nd
                parent[v] = u
                heap.decrease_key(v, nd)
                decrease_keys += 1
    return DijkstraResult(dist, parent, heap.comparisons, relax_comparisons,
                          edge_probes, decrease_keys)


def reconstruct_path(parent, source, target):
    """Follow parent pointers from target back to source. [] if unreachable."""
    if target == source:
        return [source]
    if parent[target] == -1:
        return []
    path = [target]
    while path[-1] != source:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def bellman_ford(n, edges, source=0):
    """Slow but simple shortest paths, used to check Dijkstra's answers."""
    dist = [INF] * n
    dist[source] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    return dist

import random
import unittest

import context  # noqa: F401
from dijkstra import (INF, bellman_ford, build_adjacency_lists, build_adjacency_matrix,
                      dijkstra_list_heap, dijkstra_matrix_array, reconstruct_path)
from graphs import adversarial_graph, random_graph


def run_both(n, edges):
    return (dijkstra_matrix_array(build_adjacency_matrix(n, edges)),
            dijkstra_list_heap(build_adjacency_lists(n, edges)))


class DijkstraTests(unittest.TestCase):
    def test_textbook_example(self):
        edges = [(0, 1, 10), (0, 3, 5), (1, 2, 1), (1, 3, 2), (2, 4, 4),
                 (3, 1, 3), (3, 2, 9), (3, 4, 2), (4, 0, 7), (4, 2, 6)]
        for res in run_both(5, edges):
            self.assertEqual(res.dist, [0, 8, 9, 5, 7])
            self.assertEqual(reconstruct_path(res.parent, 0, 2), [0, 3, 1, 2])

    def test_random_graphs_match_bellman_ford(self):
        rng = random.Random(12345)
        for seed in range(200):
            n = rng.randint(2, 40)
            m = rng.randint(n - 1, n * (n - 1))
            edges = random_graph(n, m, seed)
            truth = bellman_ford(n, edges)
            a, b = run_both(n, edges)
            self.assertEqual(a.dist, truth)
            self.assertEqual(b.dist, truth)
            # The matrix version's comparison count is exactly V(V-1)/2 + E.
            self.assertEqual(a.pq_comparisons + a.relax_comparisons, n * (n - 1) // 2 + m)

    def test_unreachable_vertices_stay_at_infinity(self):
        for res in run_both(4, [(0, 1, 2), (2, 3, 1)]):
            self.assertEqual(res.dist, [0, 2, INF, INF])

    def test_worst_case_graph_improves_a_distance_on_every_edge(self):
        for k in (1, 3, 7, 12):
            edges = adversarial_graph(k)
            for res in run_both(2 * k + 1, edges):
                self.assertEqual(res.decrease_keys, len(edges))
                self.assertEqual(res.dist, bellman_ford(2 * k + 1, edges))

    def test_generator_gives_exactly_m_reachable_edges(self):
        for n, m in ((2, 1), (5, 20), (30, 100)):
            edges = random_graph(n, m, seed=7)
            self.assertEqual(len({(u, v) for u, v, _ in edges}), m)
            self.assertNotIn(INF, bellman_ford(n, edges))


if __name__ == "__main__":
    unittest.main()

import random
import unittest

import context  # noqa: F401
from knapsack import (knapsack_bottom_up, knapsack_recursive, knapsack_top_down, reconstruct,
                      subproblem_graph)


def brute_force(C, w, p, i=0):
    """Try every possible count of every object, without using the recurrence."""
    if i == len(w):
        return 0
    return max(k * p[i] + brute_force(C - k * w[i], w, p, i + 1) for k in range(C // w[i] + 1))


class KnapsackTests(unittest.TestCase):
    def test_project_instances(self):
        w, p = [4, 5, 8], [7, 6, 9]
        res = knapsack_bottom_up(16, w, p)
        self.assertEqual((res.P[15], res.P[16]), (21, 28))
        self.assertEqual(reconstruct(res, w)[0], [4, 0, 0])
        self.assertEqual(knapsack_bottom_up(12, [5, 6, 7], [7, 6, 9]).P[12], 16)

    def test_subproblem_graph_of_15(self):
        nodes, edges = subproblem_graph(15, [4, 5, 8])
        self.assertEqual(nodes, [15, 11, 10, 7, 6, 5, 3, 2, 1, 0])
        self.assertEqual(len(edges), 15)

    def test_random_instances_match_brute_force(self):
        rng = random.Random(2001)
        for _ in range(300):
            n = rng.randint(1, 4)
            w = [rng.randint(1, 12) for _ in range(n)]
            p = [rng.randint(1, 20) for _ in range(n)]
            C = rng.randint(0, 30)
            res = knapsack_bottom_up(C, w, p)
            self.assertEqual(res.P[C], brute_force(C, w, p))
            self.assertEqual(res.P[C], knapsack_top_down(C, w, p)[0])
            counts, _, unused = reconstruct(res, w)
            self.assertEqual(sum(k * x for k, x in zip(counts, p)), res.P[C])
            self.assertEqual(sum(k * x for k, x in zip(counts, w)) + unused, C)
            if C <= 14 and min(w) >= 2:
                self.assertEqual(knapsack_recursive(C, w, p), res.P[C])

    def test_edge_cases(self):
        self.assertEqual(knapsack_bottom_up(0, [3], [5]).P, [0])
        self.assertEqual(knapsack_bottom_up(5, [6, 7], [10, 12]).P[5], 0)
        self.assertEqual(knapsack_bottom_up(10, [1], [2]).P[10], 20)

    def test_greedy_by_ratio_would_be_wrong(self):
        # Greedy takes the best profit/weight object first (w=6, p=7) and stops at 7.
        self.assertEqual(knapsack_bottom_up(10, [6, 5], [7, 5]).P[10], 10)


if __name__ == "__main__":
    unittest.main()

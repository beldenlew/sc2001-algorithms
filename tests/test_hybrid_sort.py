import random
import unittest
from array import array

import context  # noqa: F401  (sets up the import path)
from fast_counts import sort_and_count
from hybrid_sort import hybrid_merge_sort, merge_sort


class HybridSortTests(unittest.TestCase):
    def test_matches_builtin_sort_on_random_lists(self):
        rng = random.Random(2001)
        for _ in range(300):
            data = [rng.randint(1, 1000) for _ in range(rng.randint(0, 300))]
            for S in (1, 4, 16, 32):
                a = data[:]
                hybrid_merge_sort(a, S)
                self.assertEqual(a, sorted(data))
            a = data[:]
            merge_sort(a)
            self.assertEqual(a, sorted(data))

    def test_fast_counts_are_identical(self):
        rng = random.Random(2002)
        for _ in range(300):
            largest = rng.choice([3, 1000])  # many repeated values, or few
            data = [rng.randint(1, largest) for _ in range(rng.randint(0, 300))]
            for S in (1, 2, 4, 16, 33):
                a = data[:]
                comparisons = hybrid_merge_sort(a, S)
                self.assertEqual(sort_and_count(data, S), (a, comparisons))
            a = data[:]
            comparisons = merge_sort(a)
            self.assertEqual(sort_and_count(data), (a, comparisons))

    def test_threshold_one_is_ordinary_merge_sort(self):
        rng = random.Random(1)
        data = [rng.randint(1, 10_000) for _ in range(2_000)]
        self.assertEqual(hybrid_merge_sort(data[:], 1), merge_sort(data[:]))

    def test_works_on_arrays(self):
        a = array("I", [5, 3, 9, 1, 1])
        hybrid_merge_sort(a, 2)
        self.assertEqual(list(a), [1, 1, 3, 5, 9])

    def test_rejects_bad_threshold(self):
        with self.assertRaises(ValueError):
            hybrid_merge_sort([2, 1], 0)


if __name__ == "__main__":
    unittest.main()

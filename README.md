# Algorithm experiments: sorting, shortest paths and knapsack

Three classic algorithms written from scratch in Python, then measured to see whether they behave the way the theory says they should.

This is group coursework for SC2001 Algorithm Design and Analysis at NTU, by a team of three.

| Project | Question | What we found |
|---|---|---|
| [1. Hybrid sort](project1_hybrid_sort) | Can insertion sort make merge sort faster? | Yes, by about 17% on 10 million numbers |
| [2. Dijkstra](project2_dijkstra) | Matrix and array, or lists and min-heap? | The heap was about 100 times faster on sparse graphs, but half as fast on its worst case |
| [3. Knapsack](project3_knapsack) | Does dynamic programming really take O(nC) time? | Yes, time grew in a straight line with the capacity |

## 1. Hybrid merge sort and insertion sort

Merge sort is fast on big inputs but wastes effort splitting tiny ones. The hybrid stops splitting once a piece has `S` elements or fewer and lets insertion sort finish it.

![CPU time against the threshold S](project1_hybrid_sort/results/time_vs_S.png)

With 10 million random numbers, `S = 8` took 34.4 s and plain merge sort took 41.2 s. The hybrid made slightly *more* comparisons (221.1 million against 220.1 million), so the saving comes from less recursion and copying, not from comparing less.

The number of comparisons closely follows the estimate `n log2(n/S) + nS/4`.

### Computing the comparison counts faster

Each comparison count is deterministic: it depends on the input and on `S`, not on how long the sort takes. [`fast_counts.py`](project1_hybrid_sort/fast_counts.py) uses that to derive the exact counts without executing every comparison in the interpreter.

**Bottleneck.** In `hybrid_sort.py`, every key comparison is a separate step in the Python interpreter, with its own index arithmetic and counter update. At 10 million elements that is over 220 million iterations, so interpreter overhead dominates the running time.

**What changed**

| Step | Original | `fast_counts.py` | Why the count is the same |
|---|---|---|---|
| Merge two sorted halves, `m` elements in total | `O(m)` interpreted comparisons | One binary search, `O(log m)`, and a merge in compiled code | A merge stops when one half is exhausted, so comparisons = `m` - elements left over |
| Insert the key at position `i` | `O(i)` interpreted comparisons | One binary search, `O(log i)`, and a block move | A key is compared with each larger element before it, plus one that ends the loop unless it goes to the front |

The merge itself uses `list.sort()`. Timsort detects the two sorted runs and merges them in linear time in C. The recursion and the split points are those of `hybrid_sort.py`, and the asymptotic cost is still `O(n log n)`: the gain is a smaller constant factor.

**Result.** For `n` = 10 million and `S = 8`, one run fell from 37.3 s to 9.5 s on the same computer, about 4 times faster. All 60 counts in the [saved results](project1_hybrid_sort/results/benchmark_results.csv) were reproduced exactly, and a unit test compares both versions on 300 random lists.

**Scope.** This is used for comparison counts only. The CPU-time experiment still runs the original sorts, because their running time is what it measures, and its results haven't changed. The faster version also holds the data in Python lists, so it needs more memory than the compact arrays.

## 2. Dijkstra's algorithm, two ways

- **Adjacency matrix and an unsorted array:** O(V²), whatever the number of edges.
- **Adjacency lists and a binary min-heap:** O((V + E) log V), with a heap that supports decrease-key.

![CPU time on sparse, dense and worst-case graphs](project2_dijkstra/results/time_vs_V.png)

| Graph | Matrix + array | Lists + min-heap |
|---|---|---|
| Sparse: 8,000 vertices, 40,000 edges | 3.01 s | 0.03 s |
| Dense: 2,000 vertices, 1,999,000 edges | 0.25 s | 0.07 s |
| Worst case: 2,401 vertices, 1,441,200 edges | 0.37 s | 0.76 s |

Theory suggests that the matrix should win on dense graphs, but on random ones it didn't: under 1% of the edges in the dense graph above ever triggered a decrease-key, so the heap did little work. We then built a graph where *every* edge triggers one, and there the matrix version wins.

## 3. Unbounded knapsack

Each object can be used any number of times. The solution is written three ways: plain recursion, recursion with memoisation, and bottom-up dynamic programming that can also list the objects it chose.

![The subproblems that P(15) needs](project3_knapsack/results/subproblem_graph.png)

The arrows show each recursive call for a capacity of 15. Only 10 different subproblems exist, which is why remembering the answers helps so much.

## Run it

You need Python 3.10 or newer. The algorithms and tests use only the standard library.

```bash
python -m unittest discover -s tests        # run the tests

pip install -r requirements.txt             # matplotlib, for the plots
cd project2_dijkstra
python benchmark.py --quick                 # a small experiment

cd ../project1_hybrid_sort
python benchmark.py --counts-only           # all the comparison counts, in a few minutes
```

On some computers the command is `python3`. Your own results go into a `my_results` folder. The numbers above come from the saved runs in each `results` folder, and times will differ on another computer.

## How it was checked

- **Sorting:** compared with Python's own `sorted` on 300 random lists.
- **Comparison counts:** the two ways of counting agree on 300 random lists and on all 60 saved results.
- **Dijkstra:** compared with Bellman-Ford on 200 random graphs.
- **Knapsack:** compared with brute force on 300 random instances.

## Limits

- Pure Python is slow, so the comparison between versions matters more than the seconds.
- Times are the median of three runs. Small differences, such as between nearby values of `S`, can still be noise.

## Credits

Written with two teammates.

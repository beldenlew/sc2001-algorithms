"""Lets the tests import the three project folders."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for folder in ("project1_hybrid_sort", "project2_dijkstra", "project3_knapsack"):
    sys.path.insert(0, str(ROOT / folder))

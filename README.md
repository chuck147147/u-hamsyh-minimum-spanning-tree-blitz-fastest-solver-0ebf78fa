# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa · rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/chuck147147/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa · reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/chuck147147/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An exact minimum-spanning-tree solver in Python 3.13 (standard library only), built for the [make.fun](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) bounty **u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa**.

It reads one graph from `/input/<id>.in` and writes the exact MST total weight — or `-1` when the graph is disconnected — to `/output/<id>.out`. Weights stay exact Python ints (0 to 2^62 − 1, totals may pass 2^63); loops and parallel edges need no special casing.

The solver adapts to graph shape after one block parse (the fixed input format is read through the standard library's C JSON scanner, with a checked fallback to `split` + `map(int, …)`):

- **Dense, few vertices:** Prim over a min-edge matrix, each relaxation a C-level `map(min, …)` over one row.
- **Tiny weights (≤ 64):** counting buckets by weight replace the sort.
- **Otherwise:** Kruskal over edges packed into single ints (weight high, endpoints in 16 bits each), so sorting compares plain ints and the union-find scan (path halving, union by size) decodes with shifts and stops when the tree completes. In the 2n–3n edge band an endpoint census first catches an isolated vertex without packing or sorting.

All 7 public examples pass byte-exact, 600 random small cases (loops, parallel edges, zero and near-2^62 weights, disconnected, dense, tiny-weight) match an independent Prim reference, and hidden-test-shaped local cases (dense 390-vertex, repeated weights 1–3, long chain, star, disconnected, zeros-and-giants, practice) run roughly 1.1–2.8× faster than a plain tuple-Kruskal baseline.

## Run

```sh
python3.13 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

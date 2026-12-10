# mst-blitz-solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/KIM7667/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/KIM7667/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Fast minimum spanning tree solver in pure-stdlib Python 3.13, built for the
make.fun "Minimum Spanning Tree Blitz" bounty (fastest correct solver wins).

## Usage

Grading mode: reads the single case file `/input/<id>.in` and writes the
answer to `/output/<id>.out`. If no `/input` file exists it falls back to
stdin -> stdout for local testing:

```sh
python3 main.py < case.in
```

Input: first line `n m`, then `m` lines `u v w` (0-based vertices, weights
0..2^62-1, self-loops and parallel edges allowed). Output: one line with the
exact total weight of the minimum spanning tree, or `-1` if the graph is
disconnected (`n = 1` prints `0`).

## Algorithm

Kruskal's algorithm, tuned for where CPython actually spends its time at
100k edges with 19-digit weights:

- **Parsing** — the input is turned into a JSON array in place
  (spaces/newlines become commas via `bytes.translate`) and parsed by the
  stdlib C JSON scanner (`_json`), converting integers in C without paying
  the `json` package import cost. Falls back to `map(int, data.split())`.
- **Sorting** — edges are never materialised as tuples; the `u`/`v`/`w`
  columns are sliced out of the flat int list and only an index list is
  sorted, keyed by the weight column via `list.__getitem__`.
- **Union-find** — negative component sizes stored in the parent array,
  path halving inlined, early exit once `n-1` edges are accepted.
- **Dense graphs** — when `m` dwarfs `n`, Kruskal first runs over just the
  smallest edges selected with `heapq.nsmallest` (exact if they span,
  otherwise it falls back to the full sort).

Exact integer arithmetic throughout — totals beyond 2^63 print in full.
On the kit's practice case (17,600 vertices, 50,600 edges) it runs in
~0.10 s including interpreter startup.

## License

MIT

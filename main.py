"""Minimum Spanning Tree Blitz solver.

Kruskal's algorithm tuned for CPython startup + parse + sort cost:

* Parsing dominates at 100k edges with 19-digit weights, so the input is
  turned into a JSON array in place (spaces/newlines -> commas via
  bytes.translate) and parsed by the stdlib C JSON scanner (_json),
  which converts integers in C without importing the json package
  (that import alone costs ~11 ms).  Any failure falls back to
  map(int, data.split()).
* Edges are never materialised as tuples.  The three columns are sliced
  out of the flat int list (C-speed) and only an index list is sorted,
  keyed by the weight column via list.__getitem__ (C key extraction).
* Union-find stores negative component sizes in the parent array
  (parent[root] < 0), with path halving inlined in the Kruskal loop.
  The loop stops as soon as n-1 edges are accepted.
* Dense graphs (many more edges than vertices) first try Kruskal over
  only the smallest few thousand edges via heapq.nsmallest; if those
  already span the graph the answer is exact (full Kruskal would stop
  at the same point), otherwise it falls back to the full sort.

Exact integer arithmetic throughout; weights up to 2^62-1 and totals
beyond 2^63 are handled natively.  Pure stdlib, no network.
"""

import os
import sys

_TABLE = bytes.maketrans(b" \n", b",,")


def _parse(data):
    """Parse all whitespace-separated decimal ints in *data* into a list."""
    try:
        from _json import make_scanner

        class _Ctx:
            object_hook = None
            object_pairs_hook = None
            parse_int = int
            parse_float = float
            parse_constant = float
            strict = True
            memo = {}

        text = data.translate(_TABLE)
        if text.endswith(b","):
            text = text[:-1]
        return make_scanner(_Ctx())("[" + text.decode() + "]", 0)[0]
    except Exception:
        return list(map(int, data.split()))


def _kruskal(n, order, us, vs, ws):
    """MST weight over edges visited in *order*, or -1 if not spanning."""
    parent = [-1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        ru = u
        while parent[ru] >= 0:
            p = parent[ru]
            if parent[p] >= 0:
                parent[ru] = parent[p]
            ru = p
        rv = v
        while parent[rv] >= 0:
            p = parent[rv]
            if parent[p] >= 0:
                parent[rv] = parent[p]
            rv = p
        if ru != rv:
            if parent[ru] > parent[rv]:
                ru, rv = rv, ru
            parent[ru] += parent[rv]
            parent[rv] = ru
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def solve(data):
    ints = _parse(data)
    n = ints[0]
    if n == 1:
        return 0
    m = ints[1]
    if m < n - 1:
        return -1
    us = ints[2::3]
    vs = ints[3::3]
    ws = ints[4::3]
    del ints
    need = n - 1
    if m > 4096 and need * 16 < m:
        # Dense graph: the spanning tree almost surely sits inside the
        # smallest edges; selecting them beats sorting all m.
        from heapq import nsmallest

        k = need * 4 + 128
        if k < m:
            ans = _kruskal(n, nsmallest(k, range(m), key=ws.__getitem__),
                           us, vs, ws)
            if ans != -1:
                return ans
    order = list(range(m))
    order.sort(key=ws.__getitem__)
    return _kruskal(n, order, us, vs, ws)


def main():
    in_dir = "/input"
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        answer = str(solve(data)) + "\n"
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", name[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write(answer)
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write(str(solve(data)) + "\n")


if __name__ == "__main__":
    main()

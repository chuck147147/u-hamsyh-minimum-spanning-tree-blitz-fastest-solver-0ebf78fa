"""Minimum Spanning Tree Blitz: exact solver, fastest per case.

Reads one graph from /input/<id>.in and writes the exact MST total
weight (or -1 when disconnected) to /output/<id>.out.
Python 3.13, standard library only.

Strategy, chosen by graph shape after one block parse:
- Dense graphs on few vertices: Prim over a min-edge matrix, where
  each relaxation is a C-level map(min, ...) over one matrix row.
- Tiny integer weights: counting buckets by weight replace the sort.
- Everything else: Kruskal over edges packed into single ints
  (weight in the high bits, endpoints in 16 bits each), so the sort
  compares plain ints and the union-find scan decodes with shifts,
  stopping as soon as the tree is complete.

Weights stay exact Python ints throughout (0 to 2**62 - 1, totals may
pass 2**63); loops and parallel edges need no special casing.
"""

import os

try:
    from _json import make_scanner as _make_scanner
except ImportError:  # pragma: no cover - CPython always ships _json
    _make_scanner = None


class _ScannerContext:
    """Attributes the C JSON scanner reads; ints stay exact via int."""

    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    memo = {}


_SCAN_ONCE = _make_scanner(_ScannerContext()) if _make_scanner else None
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def parse_ints(data):
    """Parse the whole graph as ints.

    The input format is fixed (decimal ints, single spaces, LF line
    endings), so turning separators into commas makes the file a JSON
    array that the standard library's C scanner reads about a third
    faster than split + map(int, ...).  Any surprise falls back to
    the plain parse, and the element count is checked either way.
    """
    if _SCAN_ONCE is not None and data.endswith(b"\n"):
        try:
            text = "[" + data.translate(_SEPARATORS)[:-1].decode() + "]"
            nums, end = _SCAN_ONCE(text, 0)
            if end == len(text) and len(nums) == 2 + 3 * nums[1]:
                return nums
        except Exception:
            pass
    return list(map(int, data.split()))


def kruskal_packed(edges, n):
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1
    for e in edges:
        a = (e >> 16) & 65535
        b = e & 65535
        ra = parent[a]
        if ra != a:
            while parent[ra] != ra:
                parent[ra] = parent[parent[ra]]
                ra = parent[ra]
            parent[a] = ra
        rb = parent[b]
        if rb != b:
            while parent[rb] != rb:
                parent[rb] = parent[parent[rb]]
                rb = parent[rb]
            parent[b] = rb
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            total += e >> 32
            need -= 1
            if not need:
                return total
    return -1


def kruskal_buckets(buckets, n):
    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1
    for w, bucket in enumerate(buckets):
        for e in bucket:
            a = e >> 16
            b = e & 65535
            ra = parent[a]
            if ra != a:
                while parent[ra] != ra:
                    parent[ra] = parent[parent[ra]]
                    ra = parent[ra]
                parent[a] = ra
            rb = parent[b]
            if rb != b:
                while parent[rb] != rb:
                    parent[rb] = parent[parent[rb]]
                    rb = parent[rb]
                parent[b] = rb
            if ra != rb:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
                total += w
                need -= 1
                if not need:
                    return total
    return -1


def prim_matrix(us, vs, ws, n):
    inf = 1 << 62
    mat = [[inf] * n for _ in range(n)]
    for a, b, w in zip(us, vs, ws):
        if w < mat[a][b]:
            mat[a][b] = w
            mat[b][a] = w
    dist = mat[0][:]
    dist[0] = inf
    used = [0]
    total = 0
    for _ in range(n - 1):
        w = min(dist)
        if w >= inf:
            return -1
        u = dist.index(w)
        total += w
        used.append(u)
        dist = list(map(min, dist, mat[u]))
        for x in used:
            dist[x] = inf
    return total


def solve(nums):
    n = nums[0]
    m = nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    if n <= 900 and m >= 25 * n:
        return prim_matrix(us, vs, ws, n)
    # A short sample decides whether a full max() scan is worth paying
    # for: huge weights show up in the first edges of every other shape.
    top = max(ws[:64])
    if top <= 64:
        top = max(ws)
    if top <= 64:
        buckets = [[] for _ in range(top + 1)]
        for a, b, w in zip(us, vs, ws):
            buckets[w].append((a << 16) | b)
        return kruskal_buckets(buckets, n)
    if 2 * n <= m <= 3 * n:
        # In this density band an isolated vertex is plausible enough
        # that a C-level endpoint census beats packing and sorting
        # every edge only to discover the graph is disconnected.
        touched = set(us)
        touched.update(vs)
        if len(touched) < n:
            return -1
    edges = [(w << 32) | (a << 16) | b for a, b, w in zip(us, vs, ws)]
    return kruskal_packed(edges, n)


def main():
    names = sorted(os.listdir("/input"))
    with open(os.path.join("/input", names[0]), "rb") as f:
        data = f.read()
    answer = solve(parse_ints(data))
    os.makedirs("/output", exist_ok=True)
    stem = os.path.splitext(names[0])[0]
    with open(os.path.join("/output", stem + ".out"), "w") as f:
        f.write(str(answer))
        f.write("\n")


if __name__ == "__main__":
    main()

# 0/1 Knapsack Blitz — exact solver, fastest method per case.
# Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
# Python 3.13 stdlib only. No network, no stdin/stdout.
import os
import sys
from bisect import bisect_right


def dp_cap(items, W):
    # items: list of (weight, value), all weight <= W, value > 0.
    # dp[c] = best value with capacity c.
    # Two inner-loop shapes, picked by W: a plain descending loop is
    # fastest for small W (no slice allocation per item); two list
    # comprehensions win for large W. (Measured on this machine:
    # W=60 loop 0.051s vs comp 0.077s; W=8000 comp 0.078s vs loop
    # 0.089s; map(max,...) was slowest in both shapes and is not used.)
    dp = [0] * (W + 1)
    if W >= 1000:
        for wt, val in items:
            cand = [x + val for x in dp[:W + 1 - wt]]
            dp[wt:] = [a if a >= b else b for a, b in zip(dp[wt:], cand)]
    else:
        for wt, val in items:
            for c in range(W, wt - 1, -1):
                nv = dp[c - wt] + val
                if nv > dp[c]:
                    dp[c] = nv
    return dp[W]


def dp_val(items, W):
    # dp[v] = min weight achieving total value v (INF if impossible).
    # Plain descending loop measured fastest (map(min,...) ~1.8x slower).
    total = 0
    for _, v in items:
        total += v
    INF = 1 << 62
    dp = [INF] * (total + 1)
    dp[0] = 0
    for wt, val in items:
        for v in range(total, val - 1, -1):
            nw = dp[v - val] + wt
            if nw < dp[v]:
                dp[v] = nw
    # Largest v with dp[v] <= W.
    for v in range(total, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _enum_pruned(part, W):
    # All subset (weight, value) pairs of part with weight <= W,
    # pruned to the Pareto frontier: sorted by weight, strictly
    # increasing value (a pair is kept only if no lighter-or-equal
    # pair has at least its value).
    subs = [(0, 0)]
    for wt, val in part:
        subs += [(w + wt, v + val) for w, v in subs if w + wt <= W]
    subs.sort()
    out = []
    best = -1
    for w, v in subs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def mitm(items, W):
    n = len(items)
    half = n // 2
    left = _enum_pruned(items[:half], W)
    right = _enum_pruned(items[half:], W)
    rweights = [w for w, _ in right]
    best = 0
    for w, v in left:
        i = bisect_right(rweights, W - w) - 1
        if i >= 0:
            s = v + right[i][1]
            if s > best:
                best = s
    return best


def sparse(items, W):
    # Fallback Pareto-frontier DP (exact). Only reached if a case met
    # none of the cheap bounds; the rules guarantee that never happens
    # once the all-fit check has run, but stay exact regardless.
    front = [(0, 0)]
    for wt, val in items:
        cand = [(w + wt, v + val) for w, v in front if w + wt <= W]
        if not cand:
            continue
        merged = sorted(front + cand)
        new = []
        best = -1
        for w, v in merged:
            if v > best:
                new.append((w, v))
                best = v
        front = new
    return front[-1][1] if front else 0


def solve_case(items, W):
    # items: raw (weight, value) pairs of this case.
    if W <= 0 or not items:
        return 0
    usable = []
    tot_w = 0
    tot_v = 0
    for wt, val in items:
        if wt <= W and val > 0:
            usable.append((wt, val))
            tot_w += wt
            tot_v += val
    if not usable:
        return 0
    if tot_w <= W:
        return tot_v
    n = len(usable)
    if n == 1:
        return usable[0][1]
    cost_cap = n * W
    cost_val = n * tot_v
    if cost_cap <= cost_val:
        if cost_cap <= 4000000:
            return dp_cap(usable, W)
    elif cost_val <= 4000000:
        return dp_val(usable, W)
    if n <= 34:
        # Meet-in-the-middle cost ~2^(n/2); use it when both DPs are
        # too big (the guarantee says n <= 30 then) or it is cheapest.
        if cost_cap > 4000000 and cost_val > 4000000:
            return mitm(usable, W)
        if (1 << (n // 2)) < min(cost_cap, cost_val):
            return mitm(usable, W)
    # Both DPs are big: run the cheaper one only if its table fits in
    # memory, else the sparse Pareto-frontier DP (exact, no big table).
    if cost_cap <= cost_val and W <= 50000000:
        return dp_cap(usable, W)
    if cost_val <= cost_cap and tot_v <= 50000000:
        return dp_val(usable, W)
    if W <= 50000000:
        return dp_cap(usable, W)
    if tot_v <= 50000000:
        return dp_val(usable, W)
    return sparse(usable, W)


def main():
    in_dir = sys.argv[1] if len(sys.argv) > 1 else "/input"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    names.sort()
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as fh:
        data = fh.read()
    nums = iter(map(int, data.split()))
    t = next(nums, 0)
    out_lines = []
    for _ in range(t):
        n = next(nums)
        W = next(nums)
        items = [(next(nums), next(nums)) for _ in range(n)]
        out_lines.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, names[0][:-3] + ".out")
    with open(out_path, "w") as fh:
        fh.write("\n".join(out_lines))
        if out_lines:
            fh.write("\n")


if __name__ == "__main__":
    main()

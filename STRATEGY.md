# Strategy — Knapsack Blitz Solver

## Problem

Exact 0/1 knapsack, batch mode: read `/input/<id>.in`, write one optimal
integer per case to `/output/<id>.out`. Bounds: `T <= 2000`,
`N <= 20000` (<= 60000 items/test), `W <= 10^18`, weights `1..10^12`,
values `0..10^9`. Every case meets at least one of:

1. `n * W <= 2,000,000` (DP over capacities),
2. `n * total usable value <= 2,000,000` (DP over values),
3. `n <= 30` (meet-in-the-middle),
4. total usable weight `<= W` (all fit).

## Method choice (per case, in order)

1. Drop items with `weight > W` (never usable) and `value == 0`
   (never improve an answer). `n` = remaining count.
2. If `n == 0` or `W == 0` → `0`.
3. If total usable weight `<= W` → sum of values. This alone settles
   the 3 × 15,000-item all-fit hidden tests in ~0.06 s total.
4. Estimate `cost_cap = n * W`, `cost_val = n * total_value`.
   Run the cheaper DP while its cost is `<= 4,000,000` cells
   (the guarantee caps the binding one at 2,000,000; the headroom
   covers cases meeting a bound loosely).
5. If both DPs are too big and `n <= 34` → meet-in-the-middle:
   enumerate each half's subsets (weight `<= W`), prune each half to
   its Pareto frontier (sorted by weight, strictly increasing value),
   then for each left pair binary-search the best right pair that
   fits the remaining capacity. Exact-`W` pairs are included because
   the search uses `W - w` as an inclusive upper bound.
6. Otherwise run the cheaper DP if its table fits in memory
   (`W <= 5*10^7` / `total_value <= 5*10^7`), else the sparse
   Pareto-frontier DP. Both are exact; per the rules this step is
   unreachable once the all-fit check has run.

## Why no dominance / dedup pruning (the trap)

The obvious-looking optimisation — drop an item dominated by another
(weight `<=`, value `>=`), or keep only the best value per weight —
is **wrong** for 0/1 knapsack. Counterexample: items `(w=1, v=10)` and
`(w=2, v=9)` with `W=3`. The second item is dominated, yet the optimum
uses *both* (value 19); dropping it gives 10. The same trap kills
same-weight dedup (`(2,10)` + `(2,9)`, `W=4` → optimum 19, dedup
gives 10) and same-value dedup (`(1,5)` + `(2,5)`, `W=3` → optimum
10, dedup gives 5). The solver therefore never prunes by dominance;
the DP bounds already make every in-spec case cheap without it.

## DP inner loops (measured)

`main.py` was micro-benchmarked on this machine (Python 3.12, shared
VM) across the hidden-test shapes before choosing:

| shape | map(max/min, …) | plain loop | two list comps |
|---|---|---|---|
| DP-cap, n=150, W=8000 | 0.152 s | 0.089 s | **0.078 s** |
| DP-cap, n=20000, W=60 | 0.120 s | **0.051 s** | 0.077 s |
| DP-cap, n=100, W=650 | 0.008 s | 0.004 s | 0.004 s |
| DP-val, n=500, values 1–4 | 0.106 s | **0.059 s** | 0.062 s |

So DP-cap uses the plain descending loop for `W < 1000` and the
two-comprehension form for `W >= 1000`; DP-value always uses the plain
descending loop. `map()` with `int.__add__` was slowest in every shape
(per-element call overhead) and is not used.

## Correctness testing

- All 4 public examples (`ex1-brief`, `ex2-brief`, `ex3-edges`,
  `p1-practice`) match the reference outputs exactly.
- 681 generated cases checked against exhaustive subset enumeration
  (brute force): 21 hand-made edge cases (N=0, W=0, all too heavy,
  exact fit, zero values, greedy trap, reuse trap, same-weight /
  same-value / dominated-item traps, `W=10^18`, huge weights/values)
  + 600 random small cases (DP-cap / DP-value / MITM / all-fit
  shapes) + 60 medium cases (n=15–18) — **0 mismatches**.
- Hidden-like stress batches cross-checked against an independent
  oracle (plain textbook loops + sparse frontier, separate code):
  all batches match.

## Benchmarks (this machine, median of 3 runs incl. interpreter startup)

| batch (hidden-test shape) | cases | time | cap |
|---|---|---|---|
| 1500 small random (N 1–12, W 0–60) | 1500 | 0.048 s | 1.5 s |
| 3 × N=15000 all-fit | 3 | 0.063 s | 1.5 s |
| N=20000, W=4000, 250 usable | 1 | 0.089 s | 1.5 s |
| 40 mixed cases | 40 | 0.045 s | 1.5 s |
| MITM N=26/28/30, huge weights | 3 | 0.122 s | 1.6 s |
| N=150, W=8000, value ≈ weight+800 | 1 | 0.102 s | 1.6 s |
| N=20000, W=60 | 1 | 0.095 s | 1.6 s |
| 20 cases N 80–120, W 500–800 | 20 | 0.110 s | 1.6 s |
| 2 × N=500, values 1–4 | 2 | 0.151 s | 1.6 s |
| p1 practice (20 cases) | 20 | 0.111 s | 1.6 s |

Slowest batch is 0.151 s here — about 10× headroom under the 1.6 s
cap on this machine. The graders run Python ~4–5× slower than a fast
laptop and add ~0.05–0.25 s of startup, so the two tightest batches
(N=500 values 1–4, and the MITM cases) are the ones to watch, but both
still clear the cap with margin on this measurement.

## Files

- `main.py` — the solver (stdlib only: `os`, `sys`, `bisect`)
- `README.md` — entry description
- `LICENSE` — MIT, Copyright (c) 2026 Rohmat Nur Ikhsan
- `.makefun/owner.json` — payout wallet

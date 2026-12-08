# Knapsack Blitz Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rohmatnur103/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rohmatnur103/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in a single Python 3.13 file (`main.py`,
standard library only, no network). It reads a batch of cases from
`/input/<id>.in` and writes one optimal value per case to
`/output/<id>.out`.

## Method

Every case is guaranteed to meet at least one of four bounds, and the
solver picks the cheapest exact method for each case, in this order:

1. **All fit** — if the usable items' total weight is at most `W`, the
   answer is the sum of their values. No DP at all.
2. **DP over capacities** — when `n * W` is the smaller cost
   (table of `W + 1` best values, items processed in descending
   capacity order so each item is used at most once).
3. **DP over values** — when `n * total_value` is the smaller cost
   (table of minimum weight per achievable value, then the largest
   value whose weight fits in `W`).
4. **Meet-in-the-middle** — when `n <= 30` and both DPs are too big:
   enumerate both halves, prune each to its Pareto frontier, and pair
   them with binary search (exact-`W` pairs included).
5. **Sparse Pareto-frontier DP** — safety net only; the rules guarantee
   it is never reached once the all-fit check has run.

Items heavier than `W` are dropped, zero-value items are dropped (they
can never improve an answer), and no item is ever pruned by dominance:
a dominated item can still belong to the optimum together with its
dominator (e.g. `(w=1, v=10)` and `(w=2, v=9)` with `W=3`), so
dominance pruning would be wrong here. See `STRATEGY.md`.

## Run it

```sh
python3 main.py
# reads /input/<id>.in, writes /output/<id>.out
```

Local test with explicit directories (same file mode, no stdin/stdout):

```sh
python3 main.py /path/to/input-dir /path/to/output-dir
```

## Files

- `main.py` — the whole solver
- `STRATEGY.md` — method choice, benchmarks, and the dominance-pruning trap
- `LICENSE` — MIT
- `.makefun/owner.json` — owner wallet

---

Entry for the make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins" — ref=7er940pn

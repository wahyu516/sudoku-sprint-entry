# Sudoku Sprint solver

Fast pure-Python 9x9 Sudoku solver for the make.fun
"The 64-Grid Sudoku Sprint" bounty. Python 3.13, no dependencies,
no binary or native code.

## Input / output

Stdin: first line is the number of grids `n`, then `n` lines, each an
81-digit grid (`0` = empty cell).

```
2
100007090030020008009600500005300900010080002600004000300000010040000007007000300
800000000003600000070090200050007000000045700000100030001000068008500010090000400
```

Stdout: one 81-digit solution per line, in input order. Output is
deterministic: the same input always produces the same output.

Run it with:

```
python3 main.py < input.txt
```

## Algorithm

Bitmask candidate sets (one 9-bit mask per cell) with naked-single
constraint propagation and MRV branching (branch on the empty cell
with the fewest candidates). That plain mode is fastest on ordinary
grids, so every grid starts there under a 100-node search budget.

A grid that exhausts the budget is restarted in "full" mode, which
adds hidden-single propagation, a degree tie-break among MRV cells,
and least-constraining digit ordering. On famously hard grids the
extra bookkeeping pays for itself many times over; on easy grids it
would only slow things down, hence the adaptive restart.

## Local benchmark

Batch of 64 hard grids (symmetry transforms of AI Escargot, Inkala
2012, and two Norvig hardest examples; 17-23 clues), Python 3.12.3
on the development VM, median of 5 runs:

| Mode | Batch total | Per grid median | Per grid max | Valid |
|---|---|---|---|---|
| Adaptive (this entry) | 408 ms | 5.1 ms | 18.9 ms | 64/64 |
| Full mode only | 415 ms | 5.1 ms | 16.8 ms | 64/64 |
| Plain mode only | 1,154 ms | 7.3 ms | 109.6 ms | 64/64 |

On generated unique-solution grids (24-32 clues, 64 grids each) the
adaptive mode matched or beat both fixed modes (12-39 ms per batch).
Edge cases verified: empty grid solves, unsolvable and conflicting
grids are rejected, single-grid and 64-grid CLI runs produce exactly
one solution line per input grid.

[![make.fun · u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![rank](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/wahyu516/sudoku-sprint-entry/rank.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)
[![reward](https://make.fun/badge/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a/wahyu516/sudoku-sprint-entry/reward.svg)](https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a?utm_source=github&utm_medium=readme&utm_campaign=u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a)

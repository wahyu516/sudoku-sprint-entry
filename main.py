#!/usr/bin/env python3
"""Sudoku Sprint entry: fast pure-Python 9x9 Sudoku solver.

Input (stdin):
    <n>
    <81-digit grid>   (0 = empty)
    ... n grids total

Output (stdout): one 81-digit solution per line, in input order.

Algorithm: bitmask candidate sets with naked-single propagation and
MRV branching (fewest candidates first). That alone is fastest on
ordinary grids, so each grid starts in that plain mode under a small
search-node budget. A grid that exhausts the budget is restarted in
"full" mode, which adds hidden-single propagation, a degree tie-break
among MRV cells, and least-constraining digit ordering -- much faster
on famously hard grids, where the extra bookkeeping pays for itself.

No dependencies. Written for Python 3.13; also runs on 3.10+.
"""

import sys

FULL = 0x1FF  # bits 0..8 stand for digits 1..9

# Peers of each cell (same row, column, or 3x3 box), precomputed once.
PEERS = []
for _i in range(81):
    _r, _c = divmod(_i, 9)
    _p = {_r * 9 + k for k in range(9)}
    _p |= {k * 9 + _c for k in range(9)}
    _br, _bc = _r - _r % 3, _c - _c % 3
    _p |= {(_br + dr) * 9 + _bc + dc for dr in range(3) for dc in range(3)}
    _p.discard(_i)
    PEERS.append(tuple(_p))
PEERS = tuple(PEERS)

# The 27 units (9 rows, 9 columns, 9 boxes) for hidden-single scans.
UNITS = []
for _k in range(9):
    UNITS.append(tuple(_k * 9 + j for j in range(9)))
    UNITS.append(tuple(j * 9 + _k for j in range(9)))
    _br, _bc = (_k // 3) * 3, (_k % 3) * 3
    UNITS.append(tuple((_br + dr) * 9 + _bc + dc
                       for dr in range(3) for dc in range(3)))
UNITS = tuple(UNITS)

# Search nodes allowed in plain mode before restarting in full mode.
PLAIN_NODE_BUDGET = 100


class _BudgetExceeded(Exception):
    pass


def _propagate(cand, grid, stack, hidden):
    """Assign every (cell, bit) on the stack, propagating forced moves.

    Mutates cand/grid in place. Returns False on contradiction.
    Assigned cells always have candidate mask 0.
    """
    peers = PEERS
    while True:
        while stack:
            cell, bit = stack.pop()
            placed = grid[cell]
            digit = bit.bit_length()
            if placed:
                if placed != digit:
                    return False
                continue
            if not cand[cell] & bit:
                return False
            grid[cell] = digit
            cand[cell] = 0
            for peer in peers[cell]:
                mask = cand[peer]
                if mask & bit:
                    mask &= ~bit
                    if mask == 0:
                        return False
                    cand[peer] = mask
                    if mask & (mask - 1) == 0:  # single candidate left
                        stack.append((peer, mask))
        if not hidden:
            return True
        # Hidden singles: a digit that fits in only one cell of a unit.
        found = False
        for unit in UNITS:
            missing = 0
            for cell in unit:
                missing |= cand[cell]
            while missing:
                bit = missing & -missing
                missing ^= bit
                spot = -1
                for cell in unit:
                    if cand[cell] & bit:
                        if spot >= 0:
                            spot = -2
                            break
                        spot = cell
                if spot >= 0:
                    stack.append((spot, bit))
                    found = True
        if not found:
            return True


def _search(cand, grid, full, budget):
    """Branch on the MRV cell. cand/grid are already propagated.

    budget is a one-element list of remaining plain-mode nodes, or
    None in full mode (unlimited).
    """
    if budget is not None:
        budget[0] -= 1
        if budget[0] < 0:
            raise _BudgetExceeded
    best = -1
    best_mask = 0
    best_n = 10
    best_deg = -1
    for cell, mask in enumerate(cand):
        if mask:
            n = mask.bit_count()
            if n < best_n:
                best_n = n
                best = cell
                best_mask = mask
                if full:
                    best_deg = sum(1 for p in PEERS[cell] if cand[p])
                elif n == 2:
                    break  # propagation removed all singles; 2 is optimal
            elif full and n == best_n:
                deg = sum(1 for p in PEERS[cell] if cand[p])
                if deg > best_deg:
                    best_deg = deg
                    best = cell
                    best_mask = mask
    if best < 0:
        return grid
    bits = []
    mask = best_mask
    while mask:
        bit = mask & -mask
        mask ^= bit
        bits.append(bit)
    if full and len(bits) > 1:
        # Least-constraining digit first.
        bits.sort(key=lambda b: sum(1 for p in PEERS[best] if cand[p] & b))
    for bit in bits:
        cand2 = cand[:]
        grid2 = grid[:]
        if _propagate(cand2, grid2, [(best, bit)], full):
            solved = _search(cand2, grid2, full, budget)
            if solved is not None:
                return solved
    return None


def _solve_mode(givens, full):
    cand = [FULL] * 81
    grid = [0] * 81
    if not _propagate(cand, grid, givens[:], full):
        return None
    budget = None if full else [PLAIN_NODE_BUDGET]
    return _search(cand, grid, full, budget)


def solve(puzzle):
    """Return the 81-digit solution string for one puzzle, or None."""
    givens = [(cell, 1 << (ord(ch) - 49))  # '1' -> bit 0
              for cell, ch in enumerate(puzzle) if ch not in "0."]
    try:
        solved = _solve_mode(givens, full=False)
    except _BudgetExceeded:
        solved = _solve_mode(givens, full=True)
    if solved is None:
        return None
    return "".join(map(str, solved))


def main():
    data = sys.stdin.read().split()
    if not data:
        return
    n = int(data[0])
    out = []
    for puzzle in data[1:1 + n]:
        solution = solve(puzzle)
        out.append(solution if solution is not None else "0" * 81)
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

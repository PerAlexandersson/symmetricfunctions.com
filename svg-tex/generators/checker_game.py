#!/usr/bin/env python3
"""Vakil's checker game (arXiv:math/0302294, Section 2) and a validation against
an independent Littlewood-Richardson tableau counter.

Board convention (Vakil, Fig. 1): square (r, c) is row r (1 = top) and column
c (1 = left).  Black checkers: identity = antidiagonal (r, n+1-r); final =
main diagonal (r, r).  The specialization order is w0 = (e_{n-1}...e_1) ...
(e_{n-1} e_{n-2}) (e_{n-1}); move i swaps the black checkers in rows i and
i+1.  The black checker in row i descends, the one in row i+1 rises.

White checkers (Sect. 2.3): start at (a_i, b_{k+1-i}); Phase 1 by Table 2;
Phase 2 slides unhappy white checkers left or up until they are happy.
Output: the set of rows (= columns) of the white checkers on the final
diagonal.  A k-subset S <-> partition lambda_j = n-k+j-s_j (Fig. 8).

Usage: python3 checker_game.py validate [nmax]
       python3 checker_game.py trace n A B     (A, B comma-separated)
"""
import itertools
import sys
from collections import Counter


def black_moves(n):
    """List of rows i (swap rows i and i+1) in the specialization order."""
    moves = []
    for m in range(1, n):
        moves.extend(range(n - m, n))
    return moves


def initial_black(n):
    # row r -> column of its black checker
    return {r: n + 1 - r for r in range(1, n + 1)}


def happy(w, black_row_col):
    r, c = w
    col_of_row = black_row_col
    row_of_col = {cc: rr for rr, cc in col_of_row.items()}
    return row_of_col[c] <= r and col_of_row[r] <= c


def phase2(whites, blk):
    """Slide each unhappy white checker left or up; assert uniqueness."""
    new = []
    occupied_rows = {r for r, _ in whites}
    occupied_cols = {c for _, c in whites}
    for (r, c) in whites:
        if happy((r, c), blk):
            new.append((r, c))
            continue
        left = next(((r, cc) for cc in range(c - 1, 0, -1)
                     if happy((r, cc), blk)), None)
        up = next(((rr, c) for rr in range(r - 1, 0, -1)
                   if happy((rr, c), blk)), None)
        assert (left is None) != (up is None), ("phase 2 ambiguous", whites, blk, (r, c))
        target = left or up
        new.append(target)
    rows = [r for r, _ in new]
    cols = [c for _, c in new]
    assert len(set(rows)) == len(rows) and len(set(cols)) == len(cols), ("collision", new)
    return sorted(new)


def white_step(whites, blk, i):
    """One move (rows i, i+1).  Returns (new black, [(label, new whites), ...])."""
    cd = blk[i]        # descending checker at (i, cd)
    cr = blk[i + 1]    # rising checker at (i+1, cr)
    assert cr < cd, "rising checker must be left of descending checker"
    n = len(blk)
    new_blk = dict(blk)
    new_blk[i], new_blk[i + 1] = cr, cd

    crit_row = [w for w in whites if w[0] == i]
    diag = sorted(w for w in whites if w[0] - w[1] == (i + 1) - cr and w[0] >= i + 1)
    row_w = crit_row[0] if crit_row else None
    diag_w = diag[0] if diag else None

    if row_w is None:
        row_case = "no"
    elif row_w == (i, cd):
        row_case = "desc"
    else:
        row_case = "else"
    if diag_w is None:
        diag_case = "no"
    elif diag_w == (i + 1, cr):
        diag_case = "rise"
    else:
        diag_case = "else"

    def swapped():
        (r1, c1), (r2, c2) = row_w, diag_w
        rest = [w for w in whites if w not in (row_w, diag_w)]
        return rest + [(r2, c1), (r1, c2)]

    options = []
    if diag_case == "no" or row_case == "no":
        options.append(("stay", list(whites)))
    elif diag_case == "rise" or row_case == "desc":
        options.append(("swap", swapped()))
    else:  # central entry: stay, or swap if no blocker
        options.append(("stay", list(whites)))
        (r1, c1), (r2, c2) = row_w, diag_w
        rlo, rhi = sorted((r1, r2))
        clo, chi = sorted((c1, c2))
        blockers = [w for w in whites if w not in (row_w, diag_w)
                    and rlo <= w[0] <= rhi and clo <= w[1] <= chi]
        if not blockers:
            options.append(("swap", swapped()))
    return new_blk, [(lab, phase2(ws, new_blk)) for lab, ws in options], (row_case, diag_case)


def games(n, A, B, record=False):
    k = len(A)
    a, b = sorted(A), sorted(B)
    whites = sorted((a[j], b[k - 1 - j]) for j in range(k))
    blk = initial_black(n)
    if not all(happy(w, blk) for w in whites):
        return []
    states = [(whites, [])]
    for step, i in enumerate(black_moves(n), start=1):
        nxt = []
        for ws, hist in states:
            new_blk, opts, case = white_step(ws, blk, i)
            for lab, nws in opts:
                h = hist + [(step, i, dict(blk), ws, case, lab, nws, len(opts))] if record else hist
                nxt.append((nws, h))
        blk = new_blk
        states = nxt
    assert all(blk[r] == r for r in blk)
    out = []
    for ws, hist in states:
        assert all(r == c for r, c in ws)
        out.append((tuple(sorted(r for r, _ in ws)), hist))
    return out


def subset_to_partition(S, n):
    k = len(S)
    return tuple(n - k + j - s for j, s in enumerate(sorted(S), start=1))


# ---------- independent LR coefficient: count LR tableaux of shape nu/lam, content mu
def lr_coefficient(lam, mu, nu):
    lam = [x for x in lam if x]
    mu = [x for x in mu if x]
    nu = [x for x in nu if x]
    if sum(lam) + sum(mu) != sum(nu):
        return 0
    L = len(nu)
    lam = lam + [0] * (L - len(lam))
    if len(lam) > L or any(lam[i] > nu[i] for i in range(L)):
        return 0
    cells = [(r, c) for r in range(L) for c in range(nu[r] - 1, lam[r] - 1, -1)]
    # reading order: rows top to bottom, right to left (reverse reading word)
    T = {}
    count = 0
    content = [0] * (len(mu) + 1)

    def rec(idx):
        nonlocal count
        if idx == len(cells):
            count += 1
            return
        r, c = cells[idx]
        for v in range(1, len(mu) + 1):
            if content[v - 1] >= mu[v - 1]:
                continue
            if v > 1 and content[v - 1] + 1 > content[v - 2]:
                continue  # lattice condition
            if (r, c + 1) in T and T[(r, c + 1)] < v:
                continue  # weakly increasing rows
            if r > 0 and c >= lam[r - 1] and c < nu[r - 1] and T[(r - 1, c)] >= v:
                continue  # strictly increasing columns
            T[(r, c)] = v
            content[v - 1] += 1
            rec(idx + 1)
            content[v - 1] -= 1
            del T[(r, c)]

    rec(0)
    return count


def validate(nmax):
    total_pairs = 0
    for n in range(2, nmax + 1):
        for k in range(1, n):
            subsets = list(itertools.combinations(range(1, n + 1), k))
            npairs = 0
            for A in subsets:
                for B in subsets:
                    got = Counter(S for S, _ in games(n, A, B))
                    al, be = subset_to_partition(A, n), subset_to_partition(B, n)
                    for C in subsets:
                        exp = lr_coefficient(al, be, subset_to_partition(C, n))
                        assert got.get(C, 0) == exp, (n, k, A, B, C, got.get(C, 0), exp)
                    npairs += 1
            total_pairs += npairs
            print(f"Gr({k},{n}): {npairs} ordered pairs OK", flush=True)
    print("all OK, pairs checked:", total_pairs)


def board(n, blk, whites):
    rows = []
    for r in range(1, n + 1):
        s = ""
        for c in range(1, n + 1):
            b = blk[r] == c
            w = (r, c) in whites
            s += "X" if b and w else "b" if b else "w" if w else "."
        rows.append(s)
    return "\n".join(rows)


def trace(n, A, B):
    res = games(n, A, B, record=True)
    print(f"n={n} A={A} B={B}: {len(res)} games;", Counter(S for S, _ in res))
    seen = set()
    for S, hist in res:
        for (step, i, blk, ws, case, lab, nws, nopt) in hist:
            if nopt == 2 and (step, tuple(ws)) not in seen:
                seen.add((step, tuple(ws)))
                print(f"-- branch at move {step} (rows {i},{i+1}); case {case}")
                print("black before (row->col):", blk, "whites before:", ws)
                print(board(n, blk, ws))
                nb = dict(blk); nb[i], nb[i + 1] = blk[i + 1], blk[i]
                for lab2, ws2 in white_step(ws, blk, i)[1]:
                    print(lab2, ws2)
                    print(board(n, nb, ws2))


if __name__ == "__main__":
    if sys.argv[1] == "validate":
        validate(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    else:
        n = int(sys.argv[2])
        A = tuple(int(x) for x in sys.argv[3].split(","))
        B = tuple(int(x) for x in sys.argv[4].split(","))
        trace(n, A, B)

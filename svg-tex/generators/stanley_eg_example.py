#!/usr/bin/env python3
"""Edelman--Greene insertion example for stanleySymmetric.tex.

Conventions (as on the site): one-line notation; a word a_1...a_l means
w = s_{a_1} ... s_{a_l}, where w s_i swaps the entries in positions i, i+1
(permutations.tex, section reducedWord).  The page defines
    F_w = sum_{a in Red(w)} sum_{i in I(a)} x_{i_1} ... x_{i_l},
    I(a): i_1 <= ... <= i_l with a_j < a_{j+1} => i_j < i_{j+1}.

Checks (stdlib only, deterministic):
  1. Red(21543) by brute force (8 words), each checked by multiplying out.
  2. Edelman--Greene insertion (Edelman--Greene 1987; rule as in
     Billey--Jockusch--Stanley 1993 / Fomin--Greene): insert x into a row;
     if x is larger than every entry, append it; otherwise let y be the
     smallest entry > x; if y = x+1 and x is already in the row, the row is
     unchanged and x+1 is inserted into the next row; otherwise y is
     replaced by x and y is inserted into the next row.
     For each word: P, the steps where the special rule is used; the row
     reading word of P (rows bottom to top) is in Red(w); the number of
     words with a given P is f^{sh(P)}.
  3. F_w from the page's definition, as monomial coefficients in
     len = l variables, then Schur expansion through Kostka numbers;
     compared with sum_P s_{sh(P)^t} (the page's displayed formula) and
     sum_P s_{sh(P)}.
  4. Convention checks over all of S_4 and S_5: page definition vs
     (a) sum over EG tableaux of s_{sh(P)^t}; (b) the page's literal EG(w)
     (semistandard tableaux whose column reading word, columns left to right
     and each bottom to top, is reduced for w) with s_{sh(T)^t};
     (c) the page's Gessel formula sum_a F_{Des(reverse a)};
     (d) the fundamental expansion sum_a F_{Asc(a)};
     (e) decreasing factorizations w = v_1 ... v_r, x_1^{l(v_1)} ... x_r^{l(v_r)}.
  5. Writes stanleyEGInsertionSteps.tex and stanleyEGTableaux.tex.

Rust cross-check (separate): sym_poly_multipoly::schubert_polynomial on
1^4 x w gives the same monomial coefficients (stable limit definition).

Run: python3 stanleyEGExample.py
"""
import itertools
import os
from collections import Counter, defaultdict

# --------------------------------------------------------------- permutations


def times_s(w, i):
    w = list(w)
    w[i - 1], w[i] = w[i], w[i - 1]
    return tuple(w)


def length(w):
    return sum(1 for i in range(len(w)) for j in range(i + 1, len(w)) if w[i] > w[j])


def product_of_word(a, n):
    w = tuple(range(1, n + 1))
    for i in a:
        w = times_s(w, i)
    return w


def reduced_words(w):
    if length(w) == 0:
        return [()]
    out = []
    for i in range(1, len(w)):
        if w[i - 1] > w[i]:
            out += [a + (i,) for a in reduced_words(times_s(w, i))]
    return sorted(out)


def is_reduced_for(a, w):
    return len(a) == length(w) and product_of_word(a, len(w)) == tuple(w)

# ---------------------------------------------------------- EG insertion


def eg_insert(P, x):
    """Returns new P and a list of (row, letter, kind) bumping events."""
    P = [list(r) for r in P]
    events = []
    r = 0
    while True:
        if r == len(P):
            P.append([x])
            events.append((r, x, "new row"))
            return P, events
        row = P[r]
        bigger = [y for y in row if y > x]
        if not bigger:
            row.append(x)
            events.append((r, x, "append"))
            return P, events
        y = min(bigger)
        if y == x + 1 and x in row:
            events.append((r, x, "special"))
        else:
            row[row.index(y)] = x
            events.append((r, x, "bump"))
        x = y
        r += 1


def eg_insertion(a):
    P, steps = [], []
    for x in a:
        P, ev = eg_insert(P, x)
        steps.append((x, [tuple(r) for r in P], ev))
    return tuple(tuple(r) for r in P), steps


def column_reading_word(P):
    """Columns left to right, each read bottom to top (page's EG(w))."""
    return tuple(P[r][c] for c in range(len(P[0]))
                 for r in reversed(range(len(P))) if c < len(P[r]))


def row_reading_word(P):
    return tuple(x for row in reversed(P) for x in row)

# ------------------------------------------------- partitions and tableaux


def partitions(n, cap=None):
    cap = n if cap is None else cap
    if n == 0:
        yield ()
        return
    for k in range(min(n, cap), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def conj(lam):
    return tuple(sum(1 for x in lam if x > j) for j in range(lam[0])) if lam else ()


def shape(T):
    return tuple(len(r) for r in T)


def syt(lam):
    n = sum(lam)
    out = []

    def rec(rows, k):
        if k > n:
            out.append(tuple(tuple(r) for r in rows))
            return
        for i in range(len(lam)):
            if len(rows[i]) < lam[i] and (i == 0 or len(rows[i - 1]) > len(rows[i])):
                rows[i].append(k)
                rec(rows, k + 1)
                rows[i].pop()
    rec([[] for _ in lam], 1)
    return out


def kostka(lam, mu):
    """Number of SSYT of shape lam and content mu (brute force)."""
    n = sum(lam)
    cnt = 0
    letters = [i + 1 for i, m in enumerate(mu) for _ in range(m)]
    cells = [(r, c) for r in range(len(lam)) for c in range(lam[r])]
    for perm in set(itertools.permutations(letters)):
        T = dict(zip(cells, perm))
        ok = all(T[(r, c)] <= T[(r, c + 1)] for (r, c) in cells if (r, c + 1) in T) and \
            all(T[(r, c)] < T[(r + 1, c)] for (r, c) in cells if (r + 1, c) in T)
        cnt += ok
    return cnt


_kostka = {}


def schur_expand(mono):
    """mono: dict partition -> coefficient of x^mu (in >= l variables) of a
    symmetric function of degree l.  Returns its Schur expansion."""
    if not mono:
        return {}
    l = sum(next(iter(mono)))
    parts = list(partitions(l))  # reverse lex, largest first
    res = {}
    rem = dict(mono)
    for lam in parts:
        c = rem.get(lam, 0)
        if c:
            res[lam] = c
            for mu in parts:
                key = (lam, mu)
                if key not in _kostka:
                    _kostka[key] = kostka(lam, mu)
                rem[mu] = rem.get(mu, 0) - c * _kostka[key]
    assert all(v == 0 for v in rem.values()), rem
    return res

# --------------------------------------- the page's definition of F_w


def page_monomials(w):
    """Coefficient of x^mu, mu a partition, in F_w (page definition)."""
    l = length(w)
    words = reduced_words(w)
    res = Counter()
    for mu in partitions(l):
        target = tuple(i + 1 for i, m in enumerate(mu) for _ in range(m))
        for a in words:
            ok = all(target[j] < target[j + 1] for j in range(l - 1)
                     if a[j] < a[j + 1])
            res[mu] += ok
    return {mu: c for mu, c in res.items() if c}


def fundamental_monomials(sets, l):
    """sum over S in sets of F_{l,S} (strict increase at positions in S),
    as coefficients of x^mu for partitions mu."""
    res = Counter()
    for mu in partitions(l):
        seq = tuple(i + 1 for i, m in enumerate(mu) for _ in range(m))
        for S in sets:
            res[mu] += all(seq[j - 1] < seq[j] for j in S)
    return {mu: c for mu, c in res.items() if c}


def descents(a):
    return {j + 1 for j in range(len(a) - 1) if a[j] > a[j + 1]}


def ascents(a):
    return {j + 1 for j in range(len(a) - 1) if a[j] < a[j + 1]}


def literal_page_eg_tableaux(w):
    """Semistandard T (rows weak, columns strict), entries in 1..n-1, whose
    column reading word (columns left to right, each bottom to top) is a
    reduced word for w."""
    n, l = len(w), length(w)
    out = []
    for lam in partitions(l):
        cells = [(r, c) for r in range(len(lam)) for c in range(lam[r])]
        for vals in itertools.product(range(1, n), repeat=l):
            T = dict(zip(cells, vals))
            if not all(T[(r, c)] <= T[(r, c + 1)] for (r, c) in cells if (r, c + 1) in T):
                continue
            if not all(T[(r, c)] < T[(r + 1, c)] for (r, c) in cells if (r + 1, c) in T):
                continue
            word = tuple(T[(r, c)] for c in range(lam[0])
                         for r in reversed(range(len(lam))) if c < lam[r])
            if is_reduced_for(word, w):
                out.append(lam)
    return out


def decreasing_permutation_words(n):
    """All w with a strictly decreasing reduced word, keyed by w."""
    out = {}
    for k in range(0, n):
        for letters in itertools.combinations(range(1, n), k):
            a = tuple(sorted(letters, reverse=True))
            out[product_of_word(a, n)] = len(a)
    return out


def decreasing_factorization_monomials(w):
    n, l = len(w), length(w)
    dec = decreasing_permutation_words(n)
    res = Counter()
    for mu in partitions(l):
        # count v_1 ... v_r = w with l(v_i) = mu_i (r = len(mu))
        def rec(cur, k):
            if k == len(mu):
                return 1 if cur == tuple(w) else 0
            tot = 0
            for v, lv in dec.items():
                if lv == mu[k]:
                    nxt = tuple(cur[v[i] - 1] for i in range(n))  # cur * v
                    if length(nxt) == length(cur) + lv:
                        tot += rec(nxt, k + 1)
            return tot
        res[mu] = rec(tuple(range(1, n + 1)), 0)
    return {mu: c for mu, c in res.items() if c}


def sch(d):
    return " + ".join("%s s_%s" % ("" if c == 1 else c, "".join(map(str, lam)))
                      for lam, c in sorted(d.items(), reverse=True)) or "0"

# ------------------------------------------------------------- figures


FIG_HEADER = r"""\documentclass[tikz,border=4pt,11pt]{standalone}
\usepackage{amsmath,amssymb}
\definecolor{ink}{RGB}{42,52,64}
\definecolor{accent}{RGB}{146,79,26}
"""


def tableau_tikz(T, x0, y0, highlight=(), u=0.62):
    lines = []
    for r, row in enumerate(T):
        for c, v in enumerate(row):
            fill = "accent!20" if (r, c) in highlight else "white"
            lines.append(r"\filldraw[fill=%s,draw=ink,line width=.6pt] (%g,%g) rectangle (%g,%g);"
                         % (fill, x0 + c * u, y0 - r * u, x0 + (c + 1) * u, y0 - (r + 1) * u))
            lines.append(r"\node at (%g,%g) {$%d$};" % (x0 + (c + .5) * u, y0 - (r + .5) * u, v))
    return lines


def write_steps(word, steps, path):
    """One row: the tableaux after each insertion, arrows labelled by the
    inserted letter; the step using the special rule is marked."""
    u = 0.62
    body = []
    x = 0.0
    special_note = None
    for k, (letter, P, ev) in enumerate(steps):
        kinds = [e[2] for e in ev]
        if k > 0:
            lab = r"$%d$" % letter
            col = "accent" if "special" in kinds else "ink"
            below = r" node[below] {\footnotesize special}" if "special" in kinds else ""
            body.append(r"\draw[->,%s,line width=.8pt] (%g,%g) -- node[above] {%s}%s (%g,%g);"
                        % (col, x + .15, -u / 2, lab, below, x + 1.05, -u / 2))
            x += 1.2
        else:
            body.append(r"\draw[->,ink,line width=.8pt] (%g,%g) -- node[above] {$%d$} (%g,%g);"
                        % (x - .9, -u / 2, letter, x, -u / 2))
            body.append(r"\node at (%g,%g) {$\varnothing$};" % (x - 1.2, -u / 2))
            x += 0.15
        hl = set()
        if "special" in kinds:
            # mark the row where the special rule acted and the new cell
            r0 = [e for e in ev if e[2] == "special"][0][0]
            hl |= {(r0, c) for c, v in enumerate(P[r0]) if v in (letter, letter + 1)}
            special_note = (x, P, r0)
        body += tableau_tikz(P, x, 0, hl, u)
        x += len(P[0]) * u + .15
    with open(path, "w") as f:
        f.write("% Generated by stanleyEGExample.py; do not edit by hand.\n")
        f.write("%% Edelman--Greene insertion of the reduced word %s of 21543.\n"
                % "".join(map(str, word)))
        f.write("% The arrow and cells in the accent colour mark the step where\n")
        f.write("% the special rule applies.\n")
        f.write(FIG_HEADER)
        f.write("\\begin{document}\n\\begin{tikzpicture}[text=ink]\n")
        f.write("\n".join(body) + "\n\\end{tikzpicture}\n\\end{document}\n")


def write_table(groups, path):
    """One column per EG tableau P: P on top, then the reduced words
    inserting to P."""
    u = 0.62
    body = []
    colw = 3.6
    for k, (P, words) in enumerate(groups):
        x0 = k * colw
        w_ = len(P[0]) * u
        body += tableau_tikz(P, x0 + (2.2 - w_) / 2, 0, (), u)
        lam = shape(P)
        body.append(r"\node[anchor=north] at (%g,%g) {\small shape $%s$};"
                    % (x0 + 1.1, -3 * u - .25, "".join(map(str, lam))))
        for j, a in enumerate(words):
            body.append(r"\node[anchor=north] at (%g,%g) {$%s$};"
                        % (x0 + 1.1, -3 * u - 1.0 - .55 * j, "".join(map(str, a))))
    body.append(r"\draw[gray!60,line width=.4pt] (%g,%g) -- (%g,%g);"
                % (-.3, -3 * u - .85, len(groups) * colw - 1.1, -3 * u - .85))
    with open(path, "w") as f:
        f.write("% Generated by stanleyEGExample.py; do not edit by hand.\n")
        f.write("% The three Edelman--Greene tableaux of w = 21543, each with the\n")
        f.write("% reduced words that insert to it.\n")
        f.write(FIG_HEADER)
        f.write("\\begin{document}\n\\begin{tikzpicture}[text=ink]\n")
        f.write("\n".join(body) + "\n\\end{tikzpicture}\n\\end{document}\n")

# ---------------------------------------------------------------- main


def main():
    w = (2, 1, 5, 4, 3)
    words = reduced_words(w)
    assert all(is_reduced_for(a, w) for a in words)
    print("w =", "".join(map(str, w)), " length", length(w),
          " #reduced words", len(words))
    groups = defaultdict(list)
    for a in words:
        P, steps = eg_insertion(a)
        sp = [k + 1 for k, (_, _, ev) in enumerate(steps)
              if any(e[2] == "special" for e in ev)]
        groups[P].append(a)
        assert is_reduced_for(row_reading_word(P), w)
        print("  %s -> P = %s  special rule at insertion step(s) %s"
              % ("".join(map(str, a)), "/".join("".join(map(str, r)) for r in P), sp))
    for P, ws in groups.items():
        assert len(ws) == len(syt(shape(P))), (P, ws)
        col = column_reading_word(P)
        assert is_reduced_for(col, w)
        print("  column reading word of %s: %s (reduced for w)"
              % ("/".join("".join(map(str, r)) for r in P), "".join(map(str, col))))
        print("  P = %s, shape %s, %d words = f^shape"
              % ("/".join("".join(map(str, r)) for r in P), shape(P), len(ws)))

    page = schur_expand(page_monomials(w))
    eg_t = Counter(conj(shape(P)) for P in groups)
    eg = Counter(shape(P) for P in groups)
    print("F_w (page definition)      =", sch(page), "  monomials", page_monomials(w))
    print("sum_P s_{sh(P)^t}          =", sch(eg_t))
    print("sum_P s_{sh(P)}            =", sch(eg))
    assert page == dict(eg_t)

    # step-by-step insertion of the chosen word
    chosen = (3, 4, 3, 1)
    assert chosen in words
    P, steps = eg_insertion(chosen)
    print("insertion of", "".join(map(str, chosen)))
    for letter, Pk, ev in steps:
        print("  insert %d: %s   events %s" % (
            letter, "/".join("".join(map(str, r)) for r in Pk), ev))

    # convention checks over S_4, S_5
    bad = Counter()
    total = 0
    for n in (4, 5):
        for v in itertools.permutations(range(1, n + 1)):
            l = length(v)
            if l == 0:
                continue
            total += 1
            ref = page_monomials(v)
            refs = schur_expand(ref)
            Ps = Counter(eg_insertion(a)[0] for a in reduced_words(v))
            for P, c in Ps.items():
                if c != len(syt(shape(P))) or not is_reduced_for(column_reading_word(P), v):
                    bad["P count or column word"] += 1
            if dict(Counter(conj(shape(P)) for P in Ps)) != refs:
                bad["EG transpose"] += 1
            if dict(Counter(shape(P) for P in Ps)) != refs:
                bad["EG no transpose"] += 1
            if n == 4 or l <= 5:
                lit = Counter(conj(lam) for lam in literal_page_eg_tableaux(v))
                if dict(lit) != refs:
                    bad["literal page EG(w)"] += 1
                    if bad["literal page EG(w)"] <= 2:
                        print("  literal EG(w) differs for", v, ":", sch(lit), "vs", sch(refs))
            if fundamental_monomials([ascents(a) for a in reduced_words(v)], l) != ref:
                bad["sum F_Asc(a)"] += 1
            if fundamental_monomials([descents(tuple(reversed(a))) for a in reduced_words(v)], l) != ref:
                bad["page Gessel formula"] += 1
                if bad["page Gessel formula"] <= 2:
                    print("  page Gessel formula differs for", v)
            if decreasing_factorization_monomials(v) != ref:
                bad["decreasing factorizations"] += 1
    print("convention checks over %d non-identity permutations of S_4, S_5" % total,
          "(literal EG(w) only for length <= 5 in S_5):", dict(bad) or "all agree")
    assert bad["P count or column word"] == 0
    assert bad["EG transpose"] == 0 and bad["literal page EG(w)"] == 0
    assert bad["page Gessel formula"] == 0 and bad["decreasing factorizations"] == 0

    v = (2, 4, 1, 5, 3)
    print("distinguishing example 24153: F =", sch(schur_expand(page_monomials(v))),
          "; P-shapes", dict(Counter(shape(eg_insertion(a)[0]) for a in reduced_words(v))),
          "; monomials", page_monomials(v))

    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
    write_steps(chosen, steps, os.path.join(here, "stanleyEGInsertionSteps.tex"))
    order = sorted(groups.items(), key=lambda kv: shape(kv[0]), reverse=True)
    write_table(order, os.path.join(here, "stanleyEGTableaux.tex"))
    print("wrote stanleyEGInsertionSteps.tex and stanleyEGTableaux.tex")


if __name__ == "__main__":
    main()

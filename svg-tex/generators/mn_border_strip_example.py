#!/usr/bin/env python3
"""Murnaghan--Nakayama worked example for murnaghanNakayama.tex.

Checks (stdlib only, deterministic):
  1. Enumerates all border-strip tableaux of shape lambda = (3,3,2) and
     weight mu = (3,2,2,1) by brute force: chains
     () = nu^0 < nu^1 < ... < nu^4 = lambda of partitions where nu^k/nu^(k-1)
     is a border strip (connected skew shape with no 2x2 square) with mu_k
     cells.  Height of a strip = (number of rows it meets) - 1.
     Rule: Murnaghan--Nakayama rule as stated on the page,
     chi^lambda_mu = sum_T (-1)^{ht(T)}, ht(T) = sum of strip heights
     (Macdonald, Symmetric Functions and Hall Polynomials, I.7 Ex. 5;
     Stanley, EC2, Thm. 7.17.3).
  2. Recomputes chi^lambda_mu independently as the coefficient of
     x^(lambda + delta) in prod_{i<j}(x_i - x_j) * p_mu(x_1..x_l), l = 3,
     delta = (l-1, ..., 0) (Frobenius' formula; the last formula of the
     first section of the page).
  3. The recursion step of the page (Sec. mnRecursion): removing a border
     strip of size m = 3 from lambda, chi^lambda_(mu',3) = sum over nu of
     (-1)^{ht(lambda/nu)} chi^nu_mu' with mu' = (2,2,1).
  4. Writes the TikZ sources mnBorderStripExample.tex and
     mnRecursionStep.tex next to this script.

Run: python3 mnBorderStripExample.py
"""
import os
from collections import defaultdict


def cells(p):
    return {(i, j) for i, r in enumerate(p) for j in range(r)}


def is_border_strip(c):
    if not c:
        return False
    for (i, j) in c:
        if {(i + 1, j), (i, j + 1), (i + 1, j + 1)} <= c:
            return False
    start = next(iter(c))
    seen, stack = {start}, [start]
    while stack:
        i, j = stack.pop()
        for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if n in c and n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) == len(c)


def subpartitions(lam):
    def rec(i, cap):
        if i == len(lam):
            yield ()
            return
        for v in range(min(cap, lam[i]), -1, -1):
            for rest in rec(i + 1, v):
                yield (v,) + rest
    for p in rec(0, lam[0] if lam else 0):
        yield tuple(x for x in p if x > 0)


def contains(big, small):
    return cells(small) <= cells(big)


def height(inner, outer):
    d = cells(outer) - cells(inner)
    return len({i for i, _ in d}) - 1


def border_strip_tableaux(lam, mu):
    lam = tuple(lam)
    out = []

    def rec(cur, k, chain):
        if k == len(mu):
            if cur == lam:
                out.append(chain)
            return
        for nu in subpartitions(lam):
            if contains(nu, cur):
                d = cells(nu) - cells(cur)
                if len(d) == mu[k] and is_border_strip(d):
                    rec(nu, k + 1, chain + [nu])
    rec((), 0, [])
    return out


def tableau_data(lam, chain):
    full = [()] + chain
    grid = {}
    heights = []
    for k in range(1, len(full)):
        for c in cells(full[k]) - cells(full[k - 1]):
            grid[c] = k
        heights.append(height(full[k - 1], full[k]))
    return grid, heights


def mn_character(lam, mu):
    total = 0
    for chain in border_strip_tableaux(lam, mu):
        _, hs = tableau_data(lam, chain)
        total += (-1) ** sum(hs)
    return total


# ---- independent check: Frobenius coefficient extraction -------------------
def poly_mul(a, b):
    r = defaultdict(int)
    for ea, ca in a.items():
        for eb, cb in b.items():
            r[tuple(x + y for x, y in zip(ea, eb))] += ca * cb
    return {e: c for e, c in r.items() if c}


def frobenius_character(lam, mu, l=None):
    l = l or len(lam)
    lam = tuple(lam) + (0,) * (l - len(lam))
    unit = tuple([0] * l)
    poly = {unit: 1}
    for i in range(l):
        for j in range(i + 1, l):
            ei = tuple(1 if t == i else 0 for t in range(l))
            ej = tuple(1 if t == j else 0 for t in range(l))
            poly = poly_mul(poly, {ei: 1, ej: -1})
    for part in mu:
        p = {tuple(part if t == i else 0 for t in range(l)): 1 for i in range(l)}
        poly = poly_mul(poly, p)
    target = tuple(lam[i] + l - 1 - i for i in range(l))
    return poly.get(target, 0)


# ---- TikZ output -----------------------------------------------------------
HEADER = r"""\documentclass[tikz,border=4pt,11pt]{standalone}
\usepackage{amsmath}
\definecolor{ink}{RGB}{42,52,64}
\definecolor{accent}{RGB}{26,99,111}
"""


def draw_tableau(grid, x0, y0, shade, s=1.0):
    """English notation: row i goes down.  Strips with positive height are
    shaded.  Thin grey cell walls, thick ink walls between strips."""
    lines = []
    for (i, j), k in sorted(grid.items()):
        if k in shade:
            lines.append(r"\fill[accent!22] (%g,%g) rectangle (%g,%g);"
                         % (x0 + j, y0 - i, x0 + j + 1, y0 - i - 1))
    for (i, j), k in sorted(grid.items()):
        lines.append(r"\draw[gray!55,line width=.4pt] (%g,%g) rectangle (%g,%g);"
                     % (x0 + j, y0 - i, x0 + j + 1, y0 - i - 1))
    for (i, j), k in sorted(grid.items()):
        sides = {
            (i - 1, j): ((j, -i), (j + 1, -i)),
            (i + 1, j): ((j, -i - 1), (j + 1, -i - 1)),
            (i, j - 1): ((j, -i), (j, -i - 1)),
            (i, j + 1): ((j + 1, -i), (j + 1, -i - 1)),
        }
        for nb, (a, b) in sides.items():
            if grid.get(nb) != k:
                lines.append(r"\draw[ink,line width=1.3pt,line cap=round] "
                             r"(%g,%g) -- (%g,%g);"
                             % (x0 + a[0], y0 + a[1], x0 + b[0], y0 + b[1]))
    for (i, j), k in sorted(grid.items()):
        lines.append(r"\node at (%g,%g) {$%d$};" % (x0 + j + .5, y0 - i - .5, k))
    return lines


def write_gallery(lam, mu, tableaux, path):
    body = []
    per_row = 3
    dx, dy = 6.2, 5.6
    for t, chain in enumerate(tableaux):
        grid, hs = tableau_data(lam, chain)
        r, c = divmod(t, per_row)
        x0, y0 = c * dx, -r * dy
        shade = {k + 1 for k, h in enumerate(hs) if h > 0}
        body.append("%% tableau %d: heights %s" % (t + 1, hs))
        body += draw_tableau(grid, x0, y0, shade)
        sign = (-1) ** sum(hs)
        expo = "+".join(str(h) for h in hs)
        body.append(r"\node[anchor=north] at (%g,%g) {$(-1)^{%s}=%s1$};"
                    % (x0 + lam[0] / 2, y0 - len(lam) - .35, expo,
                       "+" if sign > 0 else "-"))
    total = sum((-1) ** sum(tableau_data(lam, ch)[1]) for ch in tableaux)
    with open(path, "w") as f:
        f.write("% Generated by mnBorderStripExample.py; do not edit by hand.\n")
        f.write("%% All %d border-strip tableaux of shape %s and weight %s,\n"
                % (len(tableaux), "".join(map(str, lam)), "".join(map(str, mu))))
        f.write("% English notation.  Thick lines separate the strips; strips of\n")
        f.write("%% positive height are shaded.  The signs sum to chi = %d.\n" % total)
        f.write(HEADER)
        f.write("\\begin{document}\n\\begin{tikzpicture}[text=ink,x=.62cm,y=.62cm]\n")
        f.write("\n".join(body) + "\n")
        f.write("\\end{tikzpicture}\n\\end{document}\n")


def write_recursion(lam, nu, path):
    removed = cells(lam) - cells(nu)
    grid = {c: (2 if c in removed else 1) for c in cells(lam)}
    body = []
    for (i, j) in sorted(cells(lam)):
        if (i, j) in removed:
            body.append(r"\fill[accent!22] (%g,%g) rectangle (%g,%g);"
                        % (j, -i, j + 1, -i - 1))
    body += [l for l in draw_tableau(grid, 0, 0, set())
             if not l.startswith(r"\node")]
    for (i, j) in sorted(removed):
        body.append(r"\node[accent] at (%g,%g) {$\bullet$};" % (j + .5, -i - .5))
    off = lam[0] + 2.6
    body.append(r"\draw[->,ink,line width=.8pt] (%g,%g) -- (%g,%g);"
                % (lam[0] + .6, -len(lam) / 2, off - .6, -len(lam) / 2))
    body.append(r"\node[anchor=south] at (%g,%g) {\small remove};"
                % ((lam[0] + off) / 2, -len(lam) / 2 + .05))
    body.append(r"\node[anchor=north] at (%g,%g) {\small $\mathrm{ht}=%d$};"
                % ((lam[0] + off) / 2, -len(lam) / 2 - .05, height(nu, lam)))
    for (i, j) in sorted(cells(nu)):
        body.append(r"\draw[ink,line width=.7pt] (%g,%g) rectangle (%g,%g);"
                    % (off + j, -i, off + j + 1, -i - 1))
    body.append(r"\node[anchor=north] at (%g,%g) {$\lambda=%s$};"
                % (lam[0] / 2, -len(lam) - .3, "".join(map(str, lam))))
    body.append(r"\node[anchor=north] at (%g,%g) {$\nu=%s$};"
                % (off + nu[0] / 2, -len(lam) - .3, "".join(map(str, nu))))
    with open(path, "w") as f:
        f.write("% Generated by mnBorderStripExample.py; do not edit by hand.\n")
        f.write("% The only border strip of size 3 that can be removed from\n")
        f.write("%% lambda = %s (dots); it leaves nu = %s and has height %d.\n"
                % ("".join(map(str, lam)), "".join(map(str, nu)),
                   height(nu, lam)))
        f.write(HEADER)
        f.write("\\begin{document}\n\\begin{tikzpicture}[text=ink,x=.62cm,y=.62cm]\n")
        f.write("\n".join(body) + "\n")
        f.write("\\end{tikzpicture}\n\\end{document}\n")


def main():
    lam, mu = (3, 3, 2), (3, 2, 2, 1)
    tabs = border_strip_tableaux(lam, mu)
    print("lambda =", lam, " mu =", mu)
    print("number of border-strip tableaux:", len(tabs))
    signs = []
    for chain in tabs:
        grid, hs = tableau_data(lam, chain)
        rows = ["".join(str(grid[(i, j)]) for j in range(lam[i]))
                for i in range(len(lam))]
        s = (-1) ** sum(hs)
        signs.append(s)
        print("  rows", ",".join(rows), " heights", hs, " sign", s)
    chi = sum(signs)
    print("chi via MN =", chi, " (+:%d, -:%d)" % (signs.count(1), signs.count(-1)))
    chi_frob = frobenius_character(lam, mu)
    print("chi via Frobenius coefficient extraction =", chi_frob)
    assert chi == chi_frob == 2

    # Independence of the order of mu: every ordering gives the same value.
    from itertools import permutations
    for perm in set(permutations(mu)):
        assert mn_character(lam, perm) == chi

    # Recursion step: remove a border strip of size 3 from lambda.
    m, mu_rest = 3, (2, 2, 1)
    removable = [nu for nu in subpartitions(lam)
                 if len(cells(lam) - cells(nu)) == m
                 and is_border_strip(cells(lam) - cells(nu))]
    print("strips of size", m, "removable from", lam, ":",
          [(nu, height(nu, lam)) for nu in removable])
    rec = 0
    for nu in removable:
        c = mn_character(nu, mu_rest)
        assert c == frobenius_character(nu, mu_rest)
        print("  chi^%s_%s = %d" % (nu, mu_rest, c))
        for chain in border_strip_tableaux(nu, mu_rest):
            g, hs = tableau_data(nu, chain)
            print("    rows", ",".join("".join(str(g[(i, j)])
                  for j in range(nu[i])) for i in range(len(nu))),
                  " heights", hs, " sign", (-1) ** sum(hs))
        rec += (-1) ** height(nu, lam) * c
    print("recursion value =", rec)
    assert rec == chi and removable == [(3, 1, 1)]

    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
    write_gallery(lam, mu, tabs, os.path.join(here, "mnBorderStripExample.tex"))
    write_recursion(lam, removable[0], os.path.join(here, "mnRecursionStep.tex"))
    print("wrote mnBorderStripExample.tex and mnRecursionStep.tex")


if __name__ == "__main__":
    main()

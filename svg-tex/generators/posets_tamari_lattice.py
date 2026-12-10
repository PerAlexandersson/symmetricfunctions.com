#!/usr/bin/env python3
"""Brute-force check and figure generator for the Tamari lattice T_4.

Definition used (Dyck-path form of the Tamari order, equivalent to Tamari's
bracketings / binary trees under rotation (xy)z -> x(yz)): a Dyck path is a
word in U (up) and D (down); at every valley DU let w be the shortest
nonempty Dyck factor starting at that U; replacing D w by w D is a cover.

Checks (stdlib only, deterministic):
  * 14 Dyck paths of semilength 4 and 21 cover relations;
  * the relation is acyclic and no listed cover is implied by others (it is the
    Hasse diagram of its transitive closure);
  * the closure is a lattice (every pair has a unique join and meet);
  * unique minimum UDUDUDUD and maximum UUUUDDDD; every vertex has Hasse degree 3;
  * maximal chains have lengths 3 to 6, so T_4 is not graded;
  * isomorphism with binary trees on 4 internal nodes under right rotation, via
    phi(leaf) = empty, phi(L,R) = phi(L) U phi(R) D, which maps each rotation
    to a cover and is a bijection (explicitly checked).
Writes posetsTamariLattice.tex (standalone TikZ).
Rust cross-check: tamari_check.rs (combpoly::catalan::all_area_sequences,
combinatoric_core::poset::Poset::{to_hasse_diagram, is_isomorphic}).
"""
from itertools import combinations

def dyck(n):
    out = []
    def rec(w, u, d):
        if u == n and d == n:
            out.append(w)
            return
        if u < n:
            rec(w + "U", u + 1, d)
        if d < u:
            rec(w + "D", u, d + 1)
    rec("", 0, 0)
    return out

def covers(w):
    res = []
    for i in range(len(w) - 1):
        if w[i] == "D" and w[i + 1] == "U":
            h = 0
            for j in range(i + 1, len(w)):
                h += 1 if w[j] == "U" else -1
                if h == 0:
                    break
            res.append(w[:i] + w[i + 1:j + 1] + "D" + w[j + 1:])
    return res

def area_seq(w):
    a, h = [], 0
    for c in w:
        if c == "U":
            a.append(h)
            h += 1
        else:
            h -= 1
    return "".join(map(str, a))

P = dyck(4)
E = [(a, b) for a in P for b in covers(a)]
assert len(P) == 14 and len(E) == 21
le = {(a, b): a == b for a in P for b in P}
for a, b in E:
    le[(a, b)] = True
for k in P:
    for i in P:
        for j in P:
            if le[(i, k)] and le[(k, j)]:
                le[(i, j)] = True
assert not any(le[(a, b)] and le[(b, a)] and a != b for a in P for b in P)
for a, b in E:   # no cover implied by a longer chain
    assert not any(c not in (a, b) and le[(a, c)] and le[(c, b)] for c in P)
def is_lattice():
    for a, b in combinations(P, 2):
        ups = [z for z in P if le[(a, z)] and le[(b, z)]]
        downs = [z for z in P if le[(z, a)] and le[(z, b)]]
        if len([z for z in ups if all(le[(z, u)] for u in ups)]) != 1:
            return False
        if len([z for z in downs if all(le[(d, z)] for d in downs)]) != 1:
            return False
    return True
assert is_lattice()
mins = [p for p in P if not any(b == p for _, b in E)]
maxs = [p for p in P if not covers(p)]
assert mins == ["UDUDUDUD"] and maxs == ["UUUUDDDD"]
deg = {p: 0 for p in P}
for a, b in E:
    deg[a] += 1
    deg[b] += 1
assert set(deg.values()) == {3}

def trees(n):
    if n == 0:
        return [None]
    out = []
    for l in range(n):
        for L in trees(l):
            for R in trees(n - 1 - l):
                out.append((L, R))
    return out
def phi(t):
    return "" if t is None else phi(t[0]) + "U" + phi(t[1]) + "D"
def rotations(t):
    out = []
    if t is None:
        return out
    L, R = t
    if L is not None:
        out.append((L[0], (L[1], R)))
    out += [(l2, R) for l2 in rotations(L)]
    out += [(L, r2) for r2 in rotations(R)]
    return out
T = trees(4)
assert sorted(phi(t) for t in T) == sorted(P)
rot_edges = sorted((phi(t), phi(r)) for t in T for r in rotations(t))
assert rot_edges == sorted(E)
print("T_4: 14 elements, 21 covers, lattice, degree 3, matches rotation order")
def chain_lengths(v):
    ups = covers(v)
    if not ups:
        return {0}
    return {1 + l for u in ups for l in chain_lengths(u)}
lengths = chain_lengths("UDUDUDUD")
assert min(lengths) == 3 and max(lengths) == 6
print("maximal chain lengths:", sorted(lengths))
print("strict comparable pairs:", sum(1 for a in P for b in P if a != b and le[(a, b)]))

# ---------------------------------------------------------------- figure
# Layout: x/y grid positions from a crossing-minimising search (anneal2.py,
# local_opt2.py in this directory) followed by small manual adjustments;
# 2 edge crossings (the edge 0011 -> 0012 crosses two others), all covers
# point upwards, no edge passes through a vertex box.
POS = {'0000': (0, 0), '0001': (4, 3), '0010': (-4, 2), '0011': (-4, 5),
       '0012': (4, 7), '0100': (1, 2), '0101': (3, 4.5), '0110': (-1, 3),
       '0111': (1, 4), '0112': (1, 5.5), '0120': (-2.5, 4), '0121': (-1, 5),
       '0122': (-2, 7), '0123': (0, 9)}
for a_, b_ in E:     # every cover is drawn upwards
    assert POS[area_seq(b_)][1] > POS[area_seq(a_)][1]
XU, YU = 1.25, 1.12
S = 0.165        # Dyck step size
BW, BH = 1.62, 0.92
lines = [r"""\documentclass[tikz,border=2mm]{standalone}
\usepackage{amsmath}
% Generated by posetsTamariLattice.py: Hasse diagram of the Tamari lattice
% T_4 on the 14 Dyck paths of semilength 4 (minimum at the bottom).
\definecolor{pBlue}{RGB}{86,139,190}
\definecolor{pAlgae}{RGB}{87,115,135}
\definecolor{ink}{RGB}{42,52,64}
\begin{document}
\begin{tikzpicture}[
    edge/.style={draw=pAlgae, line width=1.1pt},
    box/.style={draw=pBlue, fill=white, line width=0.9pt, rounded corners=3pt},
    base/.style={draw=black!25, line width=0.4pt},
    dyck/.style={draw=ink, line width=1.2pt, line join=round, line cap=round}
  ]"""]
lab = {p: area_seq(p) for p in P}
xy = {lab[p]: (POS[lab[p]][0] * XU, POS[lab[p]][1] * YU) for p in P}
for a, b in E:
    (x1, y1), (x2, y2) = xy[lab[a]], xy[lab[b]]
    lines.append(r"  \draw[edge] (%.3f,%.3f) -- (%.3f,%.3f);" % (x1, y1, x2, y2))
for p in P:
    x, y = xy[lab[p]]
    lines.append(r"  \draw[box] (%.3f,%.3f) rectangle (%.3f,%.3f);"
                 % (x - BW / 2, y - BH / 2, x + BW / 2, y + BH / 2))
    x0, y0 = x - 4 * S, y - 2 * S - 0.0
    lines.append(r"  \draw[base] (%.3f,%.3f) -- (%.3f,%.3f);" % (x0, y0, x0 + 8 * S, y0))
    pts, h = [(x0, y0)], 0
    for i, c in enumerate(p):
        h += 1 if c == "U" else -1
        pts.append((x0 + (i + 1) * S, y0 + h * S))
    lines.append(r"  \draw[dyck] " + " -- ".join("(%.3f,%.3f)" % q for q in pts) + ";")
lines.append(r"\end{tikzpicture}")
lines.append(r"\end{document}")
with open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "src", "posetsTamariLattice.tex"), "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("wrote posetsTamariLattice.tex")

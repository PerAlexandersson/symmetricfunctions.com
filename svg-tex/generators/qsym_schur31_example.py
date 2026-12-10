#!/usr/bin/env python3
"""Brute-force check of the s_{31} example on standardQuasiSymmetricFunctions.tex.

  * SYT of shape (3,1) and their descent sets (i in DES(T) iff i+1 lies in a
    lower row than i; preliminaries.tex, label tableauDescentSet);
  * s_{31}(x_1..x_4) as the sum over SSYT (rows weakly increasing, columns
    strictly increasing, English notation) of x^T, expanded in monomials;
  * M_alpha coefficient = coefficient of x_1^{a_1}...x_l^{a_l} (definition of
    M_alpha on the page; 4 variables suffice for degree 4);
  * F_alpha = sum_{beta refines alpha} M_beta (gessel.tex) for 13, 22, 31, and
    F_13 + F_22 + F_31 has the same M-coefficients as s_31;
  * the m-coefficients 1,1,2,3 equal the numbers of SSYT of shape 31 and
    content 31, 22, 211, 1111 (Kostka numbers).
Rust cross-check: qsym_check.rs (SymmetricFunction::schur, symmetric_to_quasisymmetric,
QSymFunction::to_fundamental_basis, Tableau::standard_tableaux / descent_set).
"""
from itertools import product, permutations
from collections import Counter

shape = (3, 1)
cells = [(r, c) for r, l in enumerate(shape) for c in range(l)]

def is_ssyt(T):
    for (r, c), v in T.items():
        if (r, c + 1) in T and T[(r, c + 1)] < v:
            return False
        if (r + 1, c) in T and T[(r + 1, c)] <= v:
            return False
    return True

syt = []
for perm in permutations(range(1, 5)):
    T = dict(zip(cells, perm))
    if is_ssyt(T):
        row = {v: r for (r, c), v in T.items()}
        des = [i for i in range(1, 4) if row[i + 1] > row[i]]
        syt.append((T, des))
for T, des in syt:
    print("SYT rows", [[T[(r, c)] for c in range(shape[r])] for r in range(2)], "DES", des)
assert sorted(tuple(d) for _, d in syt) == [(1,), (2,), (3,)]

poly = Counter()
for vals in product(range(1, 5), repeat=len(cells)):
    T = dict(zip(cells, vals))
    if is_ssyt(T):
        exp = [0] * 4
        for v in vals:
            exp[v - 1] += 1
        poly[tuple(exp)] += 1

def compositions(n):
    if n == 0:
        yield ()
        return
    for first in range(1, n + 1):
        for rest in compositions(n - first):
            yield (first,) + rest

def M_coeff(alpha):
    return poly[tuple(alpha) + (0,) * (4 - len(alpha))]

s_in_M = {a: M_coeff(a) for a in compositions(4) if M_coeff(a)}
print("s_31 in M:", s_in_M)

def refines(beta, alpha):
    sb = set(); t = 0
    for b in beta[:-1]:
        t += b; sb.add(t)
    sa = set(); t = 0
    for a in alpha[:-1]:
        t += a; sa.add(t)
    return sa <= sb

F_sum = Counter()
for alpha in [(1, 3), (2, 2), (3, 1)]:
    terms = [b for b in compositions(4) if refines(b, alpha)]
    print("F_%s =" % "".join(map(str, alpha)), " + ".join("M_" + "".join(map(str, b)) for b in terms))
    for b in terms:
        F_sum[b] += 1
assert dict(F_sum) == s_in_M
m = Counter()
for a, v in s_in_M.items():
    m[tuple(sorted(a, reverse=True))] = v   # all rearrangements share the coefficient
for a, v in s_in_M.items():
    assert s_in_M[a] == m[tuple(sorted(a, reverse=True))]
print("s_31 in m:", dict(m))
assert dict(m) == {(3, 1): 1, (2, 2): 1, (2, 1, 1): 2, (1, 1, 1, 1): 3}
print("all checks passed")

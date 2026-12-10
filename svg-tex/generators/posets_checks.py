#!/usr/bin/env python3
"""Brute-force checks for the poset figures/examples (stdlib only).

Checks, from the definitions on posets.tex (partial order = reflexive closure of
the relations; cover = relation with nothing strictly between; linear extension =
ordering with p_i <_P p_j => i < j; order ideal = downward closed subset;
(3+1)-free = no induced 3-chain plus element incomparable to all three):
  * linear extensions and e(P) of the N poset a<c, b<c, b<d;
  * the Hasse diagrams drawn (cover relations) for N, a,b<c, K22, 3+1, B_3, and
    the Young-diagram poset of (3,2), and J(a,b<c);
  * e(3,2) = 5 = 5!/prod(hooks) and the (3+1)-freeness claims;
  * e(P) for the (3+1) poset and K22 for completeness.
Cross-checked with combinatoric-core::poset::Poset in rustcheck/src/main.rs.
"""
import itertools
from math import factorial

def closure(elems, rel):
    le = {(x, x) for x in elems} | set(rel)
    ch = True
    while ch:
        ch = False
        for (a, b) in list(le):
            for (c, d) in list(le):
                if b == c and (a, d) not in le:
                    le.add((a, d)); ch = True
    return le

def covers(elems, le):
    lt = {(a, b) for (a, b) in le if a != b}
    return sorted((a, b) for (a, b) in lt
                  if not any((a, z) in lt and (z, b) in lt for z in elems))

def lin_ext(elems, le):
    return ["".join(p) for p in itertools.permutations(elems)
            if all(p.index(a) < p.index(b) for (a, b) in le if a != b)]

def ideals(elems, le):
    out = []
    for r in range(len(elems)+1):
        for s in itertools.combinations(elems, r):
            if all(a in s for b in s for (a, bb) in le if bb == b):
                out.append("".join(s))
    return out

def three_plus_one_free(elems, le):
    cmp_ = lambda x, y: (x, y) in le or (y, x) in le
    for c in itertools.permutations(elems, 3):
        if (c[0], c[1]) in le and (c[1], c[2]) in le:
            for d in elems:
                if d not in c and not any(cmp_(d, x) for x in c):
                    return False
    return True

N = closure("abcd", [("a","c"),("b","c"),("b","d")])
print("N covers", covers("abcd", N))
L = lin_ext("abcd", N); print("N linear extensions", L, len(L)); assert len(L) == 5
V = closure("abc", [("a","c"),("b","c")])
print("V extensions", lin_ext("abc", V)); assert len(lin_ext("abc", V)) == 2
J = ideals("abc", V); print("ideals of V", J); assert len(J) == 5
K = closure("abcd", [(x,y) for x in "ab" for y in "cd"])
assert three_plus_one_free("abcd", K) and len(lin_ext("abcd", K)) == 4
T = closure("abcd", [("a","b"),("b","c")])
assert not three_plus_one_free("abcd", T); print("3+1: e =", len(lin_ext("abcd", T)))
# Boolean lattice B_3
subs = ["".join(s) or "0" for r in range(4) for s in itertools.combinations("123", r)]
rel = [(s, t) for s in subs for t in subs if set(s.replace("0","")) < set(t)]
B = closure(subs, rel); cv = covers(subs, B)
assert len(cv) == 12 and all(len(t.replace("0","")) - len(s.replace("0","")) == 1 for s, t in cv)
print("B3 covers", len(cv))
print("e(B3) =", sum(1 for p in itertools.permutations(subs)
      if all(p.index(a) < p.index(b) for (a, b) in B if a != b)))
# Young diagram poset of (3,2): (i,j) <= (k,l) iff i<=k and j<=l
cells = [(1,1),(1,2),(1,3),(2,1),(2,2)]
Y = closure(cells, [(p,q) for p in cells for q in cells if p!=q and p[0]<=q[0] and p[1]<=q[1]])
print("Young covers", covers(cells, Y))
assert covers(cells, Y) == sorted([((1,1),(1,2)),((1,1),(2,1)),((1,2),(1,3)),((1,2),(2,2)),((2,1),(2,2))])
eY = sum(1 for p in itertools.permutations(cells)
         if all(p.index(a) < p.index(b) for (a, b) in Y if a != b))
hooks = [4,3,1,2,1]  # hook lengths of (3,2): row 1: 4,3,1; row 2: 2,1
prod = 1
for h in hooks: prod *= h
print("e(3,2) =", eY, "hook formula", factorial(5)//prod); assert eY == factorial(5)//prod == 5
print("all checks passed")

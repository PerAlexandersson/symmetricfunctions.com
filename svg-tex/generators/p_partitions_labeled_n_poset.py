#!/usr/bin/env python3
"""Brute-force check for the labeled N-poset example on pPartitions.tex.

Poset P on {a,b,c,d}: covers a<c, b<c, b<d.  Labels w(a)=2, w(b)=3, w(c)=1,
w(d)=4.  Page convention (pPartitionDefinition): f: P -> {1,2,...},
x<y => f(x) <= f(y), and x<y with w(x) > w(y) => f(x) < f(y).
Jordan--Hoelder set (pPartitionInGessel / posets.tex): label words of the
linear extensions; Gamma = sum F_{n,DES(pi)} (EC2 eq. (7.95)).

Checks (stdlib only, deterministic):
  1. the linear extensions, their label words, descent sets, compositions,
     comaj = sum_{i in DES}(n-i) and maj = sum_{i in DES} i;
  2. principal specialisation of each F_{4,S}, S subset of [3]: brute-force
     sum over 1 <= b_1 <= ... <= b_4 with strict steps at S of
     q^{sum (b_i - 1)} equals q^{sum_{i in S}(4-i)} / prod_{j=1}^4 (1-q^j)
     up to q^DEG;
  3. brute-force sum over (P,w)-partitions f of q^{sum (f(x)-1)} equals
     sum_pi q^{comaj(pi)} / prod (1-q^j) up to q^DEG, and differs from the
     maj version.
Rust cross-check: ppartition_check.rs (sym_poly_qsym
p_partition_linear_extensions_with_labels / p_partition_generating_function_with_labels,
combpoly statistics Stat::Comaj / Stat::Maj).
"""
from itertools import permutations, product

DEG = 12
names = "abcd"
covers = [("a", "c"), ("b", "c"), ("b", "d")]
w = {"a": 2, "b": 3, "c": 1, "d": 4}
n = 4

def series_div(num):
    s = num[:] + [0] * (DEG + 1 - len(num))
    s = s[:DEG + 1]
    for i in range(1, n + 1):
        for j in range(i, DEG + 1):
            s[j] += s[j - i]
    return s

# 1. linear extensions
ext = []
for perm in permutations(names):
    pos = {x: i for i, x in enumerate(perm)}
    if all(pos[x] < pos[y] for x, y in covers):
        ext.append(perm)
rows = []
for perm in ext:
    word = [w[x] for x in perm]
    des = [i + 1 for i in range(n - 1) if word[i] > word[i + 1]]
    cuts = [0] + des + [n]
    comp = [cuts[i + 1] - cuts[i] for i in range(len(cuts) - 1)]
    comaj = sum(n - i for i in des)
    maj = sum(des)
    rows.append((perm, word, des, comp, comaj, maj))
    print("".join(perm), "".join(map(str, word)), "DES", des, "comp", comp,
          "comaj", comaj, "maj", maj)
assert len(ext) == 5
jh = sorted("".join(map(str, r[1])) for r in rows)
assert jh == ["2314", "2341", "3214", "3241", "3421"]

# 2. principal specialisation of F_{4,S}
for mask in range(8):
    S = [i for i in (1, 2, 3) if mask >> (i - 1) & 1]
    brute = [0] * (DEG + 1)
    for b in product(range(1, DEG + 2), repeat=n):
        if all(b[i] <= b[i + 1] for i in range(n - 1)) and \
           all(b[i - 1] < b[i] for i in S):
            e = sum(x - 1 for x in b)
            if e <= DEG:
                brute[e] += 1
    num = [0] * (DEG + 1)
    num[sum(n - i for i in S)] = 1
    assert brute == series_div(num), S
print("ps(F_{4,S}) = q^{sum_{i in S}(4-i)}/prod(1-q^j): checked for all S up to q^%d" % DEG)

# 3. (P,w)-partitions
brute = [0] * (DEG + 1)
for vals in product(range(1, DEG + 2), repeat=n):
    f = dict(zip(names, vals))
    ok = all((f[x] < f[y]) if w[x] > w[y] else (f[x] <= f[y]) for x, y in covers)
    e = sum(v - 1 for v in vals)
    if ok and e <= DEG:
        brute[e] += 1
num_comaj = [0] * (DEG + 1)
num_maj = [0] * (DEG + 1)
for r in rows:
    num_comaj[r[4]] += 1
    num_maj[r[5]] += 1
s_comaj = series_div(num_comaj)
s_maj = series_div(num_maj)
print("numerator (comaj):", num_comaj[:7])
print("numerator (maj):  ", num_maj[:7])
print("brute force:      ", brute)
print("comaj series:     ", s_comaj)
print("maj series:       ", s_maj)
assert brute == s_comaj
assert brute != s_maj
# first few P-partitions, for the text
small = []
for vals in product(range(1, 5), repeat=n):
    f = dict(zip(names, vals))
    if all((f[x] < f[y]) if w[x] > w[y] else (f[x] <= f[y]) for x, y in covers):
        if sum(v - 1 for v in vals) <= 2:
            small.append(vals)
print("(P,w)-partitions with excess <= 2 (f(a),f(b),f(c),f(d)):", sorted(small))
print("all checks passed")

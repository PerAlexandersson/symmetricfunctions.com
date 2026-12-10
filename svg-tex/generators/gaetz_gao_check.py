#!/usr/bin/env python3
"""Verification of the Gaetz--Gao rank-3 correspondences (arXiv:2408.07863v2).

Objects (all for the triangular grid Delta_n of side n):
  * interlacing triangular arrays T_{3,n}                 (Def. 2.1, enumerated directly)
  * 1/2/3-puzzles P_n                                     (Def. 3.1)
  * 0/1/10-puzzles                                        (Section 5.1)
  * proper vertex 4-colourings C_n, base point coloured 0 (Section 4.1)
Maps:
  * script-T : P_n -> T_{3,n}, read boundary of lower-left Delta_k clockwise (Def. 3.2, Thm 3.5)
  * script-P : C_n -> P_n, edge label = XOR of endpoint colours (Def. 4.1, Thm 4.2)
  * Knutson relabelling 1/2/3 -> 0/1/10 by edge direction (Prop. 5.1)
Checks: bijectivity of all maps for n <= NMAX; Props 5.6/5.7 (pattern avoidance in T^(2)
<-> no Delta / nabla 10-10-10 piece); and, for 0/1 boundaries, that puzzles with no
10-10-10 piece are counted by Littlewood--Richardson coefficients computed by an
independent LR-tableau counter.  Finally prints the chosen figure example.

Coordinates follow svg-tex/lib/lr-planar-models.tex: vertex (r,c), 0<=c<=r<=n, apex (0,0),
base point (n,0) = lower-left.  Edges H(r,c)=(r,c)-(r,c+1) (horizontal),
L(r,c)=(r+1,c)-(r,c) ("/"), R(r,c)=(r,c)-(r+1,c+1) ("\\").
"""
import itertools
import sys
from collections import Counter

NMAX = int(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else 4


# ---------------------------------------------------------------- grid
def edges(n):
    es = []
    for r in range(n):
        for c in range(r + 1):
            es.append(('L', r, c))
            es.append(('R', r, c))
    for r in range(1, n + 1):
        for c in range(r):
            es.append(('H', r, c))
    return es


def search_order(n):
    """Edges row by row (by lower endpoint), so faces are completed early in backtracking."""
    return sorted(edges(n), key=lambda e: (max(v[0] for v in ends(e)), min(v[1] for v in ends(e)),
                                           'LRH'.index(e[0])))


def ends(e):
    d, r, c = e
    if d == 'H':
        return (r, c), (r, c + 1)
    if d == 'L':
        return (r + 1, c), (r, c)
    return (r, c), (r + 1, c + 1)


def up_faces(n):  # (L, R, H) = (left "/", right "\", bottom)
    return [(('L', r, c), ('R', r, c), ('H', r + 1, c)) for r in range(n) for c in range(r + 1)]


def down_faces(n):  # (H, R, L) = (top, left "\", right "/")
    return [(('H', r, c), ('R', r, c), ('L', r, c + 1)) for r in range(1, n) for c in range(r)]


def vertices(n):
    return [(r, c) for r in range(n + 1) for c in range(r + 1)]


def boundary(n, lab):
    """Clockwise from base point (n,0): left side up, right side down, bottom right->left."""
    left = tuple(lab[('L', r, 0)] for r in range(n - 1, -1, -1))
    right = tuple(lab[('R', t, t)] for t in range(n))
    bottom = tuple(lab[('H', n, c)] for c in range(n - 1, -1, -1))
    return left, right, bottom


# ---------------------------------------------------------------- colourings
def colourings(n):
    vs = vertices(n)
    nbrs = {v: [] for v in vs}
    for e in edges(n):
        a, b = ends(e)
        nbrs[a].append(b)
        nbrs[b].append(a)
    order = sorted(vs, key=lambda v: (-v[0], v[1]))  # start at base point (n,0)
    assert order[0] == (n, 0)
    out = []
    col = {}

    def rec(i):
        if i == len(order):
            out.append(dict(col))
            return
        v = order[i]
        choices = [0] if i == 0 else range(4)
        for x in choices:
            if all(col.get(w) != x for w in nbrs[v]):
                col[v] = x
                rec(i + 1)
                del col[v]
    rec(0)
    return out


def script_P(n, col):
    """Def. 4.1: label = nonzero colour if one end is 0, else the third nonzero colour (= XOR)."""
    lab = {}
    for e in edges(n):
        a, b = ends(e)
        ca, cb = col[a], col[b]
        if 0 in (ca, cb):
            lab[e] = ({ca, cb} - {0}).pop()
        else:
            lab[e] = ({0, 1, 2, 3} - {0, ca, cb}).pop()
        assert lab[e] == ca ^ cb
    return lab


# ---------------------------------------------------------------- puzzles
def puzzles_123(n):
    es = search_order(n)
    faces = up_faces(n) + down_faces(n)
    face_of = {e: [] for e in es}
    for f in faces:
        for e in f:
            face_of[e].append(f)
    out = []
    lab = {}

    def ok(e):
        for f in face_of[e]:
            vals = [lab[x] for x in f if x in lab]
            if len(vals) != len(set(vals)):
                return False
        return True

    def rec(i):
        if i == len(es):
            out.append(dict(lab))
            return
        e = es[i]
        for x in (1, 2, 3):
            lab[e] = x
            if ok(e):
                rec(i + 1)
            del lab[e]
    rec(0)
    return out


# Prop. 5.1 (Knutson): "/"-edges 2,3,1 -> 0,1,10; horizontal 3,1,2 -> 0,1,10; "\" 1,2,3 -> 0,1,10
KNUTSON = {'L': {2: '0', 3: '1', 1: '10'},
           'H': {3: '0', 1: '1', 2: '10'},
           'R': {1: '0', 2: '1', 3: '10'}}
# 0/1/10 pieces as (slash, horizontal, backslash) labels; nabla faces are 180-degree rotations,
# which preserve edge directions, so the same list applies to both orientations.
PIECES_0110 = {('0', '0', '0'), ('1', '1', '1'), ('0', '1', '10'), ('1', '10', '0'),
               ('10', '0', '1'), ('10', '10', '10')}


def knutson(lab):
    return {e: KNUTSON[e[0]][x] for e, x in lab.items()}


def face_dirs(f, lab):
    d = {e[0]: lab[e] for e in f}
    return (d['L'], d['H'], d['R'])


def puzzles_0110(n):
    es = search_order(n)
    faces = up_faces(n) + down_faces(n)
    face_of = {e: [] for e in es}
    for f in faces:
        for e in f:
            face_of[e].append(f)
    out = []
    lab = {}

    def ok(e):
        for f in face_of[e]:
            d = {x[0]: lab[x] for x in f if x in lab}
            if not any(all(d.get(k, v) == v for k, v in zip('LHR', piece))
                       for piece in PIECES_0110):
                return False
        return True

    def rec(i):
        if i == len(es):
            out.append(dict(lab))
            return
        e = es[i]
        for x in ('0', '1', '10'):
            lab[e] = x
            if ok(e):
                rec(i + 1)
            del lab[e]
    rec(0)
    return out


def has_up_101010(n, lab):
    return any(all(lab[e] == '10' for e in f) for f in up_faces(n))


def has_down_101010(n, lab):
    return any(all(lab[e] == '10' for e in f) for f in down_faces(n))


# ---------------------------------------------------------------- arrays
def script_T(n, lab):
    """Def. 3.2: row k = labels clockwise around the lower-left Delta_k from its base point."""
    rows = []
    for k in range(1, n + 1):
        top = n - k
        left = [lab[('L', r, 0)] for r in range(n - 1, top - 1, -1)]
        right = [lab[('R', top + t, t)] for t in range(k)]
        bottom = [lab[('H', n, c)] for c in range(k - 1, -1, -1)]
        rows.append((tuple(left), tuple(right), tuple(bottom)))
    return tuple(rows)  # rows[k-1] = (T^(1)_{.,k}, T^(2)_{.,k}, T^(3)_{.,k})


def arrays_direct(n):
    """Def. 2.1 with m = 3: row k has each of 1,2,3 exactly k times; equal entries of row k
    are separated (in horizontal coordinate h = i*n + j - (n+k)/2) by entries of row k-1."""
    def hpos(i, j, k):  # doubled horizontal coordinate
        return 2 * (i * n + j) - (n + k)

    def rows_after(prev, k):
        pos = [hpos(i, j, k) for i in (1, 2, 3) for j in range(1, k + 1)]
        qpos = {a: [] for a in (1, 2, 3)}
        if prev is not None:
            ppos = [hpos(i, j, k - 1) for i in (1, 2, 3) for j in range(1, k)]
            for p, a in zip(ppos, prev):
                qpos[a].append(p)
        res = []
        word = []
        cnt = {1: 0, 2: 0, 3: 0}

        def rec(t):
            if t == 3 * k:
                res.append(tuple(word))
                return
            for a in (1, 2, 3):
                if cnt[a] == k:
                    continue
                if prev is not None and sum(q < pos[t] for q in qpos[a]) != cnt[a]:
                    continue
                cnt[a] += 1
                word.append(a)
                rec(t + 1)
                word.pop()
                cnt[a] -= 1
        rec(0)
        return res

    out = []

    def build(k, prev, acc):
        if k > n:
            out.append(tuple(acc))
            return
        for w in rows_after(prev, k):
            row = (w[:k], w[k:2 * k], w[2 * k:])
            build(k + 1, w, acc + [row])
    build(1, None, [])
    return out


def T2(arr, j, k):  # T^(2)_{j,k}, 1-based
    return arr[k - 1][1][j - 1]


def avoids_delta_c(n, arr):
    for k in range(1, n):
        for j in range(1, k + 1):
            x, ul, ur = T2(arr, j, k), T2(arr, j, k + 1), T2(arr, j + 1, k + 1)
            if (x, ul) == (1, 3) or (x, ul, ur) == (3, 3, 2):
                return False
    return True


def avoids_delta_d(n, arr):
    for k in range(1, n):
        for j in range(1, k + 1):
            x, ul, ur = T2(arr, j, k), T2(arr, j, k + 1), T2(arr, j + 1, k + 1)
            if (x, ur) == (2, 3) or (x, ul, ur) == (3, 1, 3):
                return False
    return True


def avoids_nabla_c(n, arr):
    for k in range(1, n):
        for j in range(1, k + 1):
            if (T2(arr, j, k), T2(arr, j, k + 1)) == (3, 1):
                return False
        for j in range(1, k):
            if (T2(arr, j, k), T2(arr, j + 1, k), T2(arr, j + 1, k + 1)) == (2, 3, 3):
                return False
    return True


def avoids_nabla_d(n, arr):
    for k in range(1, n):
        for j in range(1, k + 1):
            if (T2(arr, j, k), T2(arr, j + 1, k + 1)) == (3, 2):
                return False
        for j in range(1, k):
            if (T2(arr, j, k), T2(arr, j + 1, k), T2(arr, j + 1, k + 1)) == (3, 1, 3):
                return False
    return True


# ---------------------------------------------------------------- LR (independent)
def partition_of(xi):
    """0/1 word -> partition: for each 1, the number of 0s after it.  Applied to the NW and NE
    sides read clockwise and to the S side read left to right (the lrSurveyKT convention:
    NW lambda, NE mu, S nu, count = c^nu_{lambda,mu})."""
    parts = [xi[i + 1:].count('0') for i, x in enumerate(xi) if x == '1']
    return tuple(sorted((p for p in parts if p), reverse=True))


def lr_coefficient(lam, mu, nu):
    """Count LR tableaux of shape nu/lam and content mu (rows weak, columns strict,
    reverse reading word lattice)."""
    if sum(lam) + sum(mu) != sum(nu):
        return 0
    L = list(lam) + [0] * (len(nu) - len(lam))
    if len(L) > len(nu) or any(L[i] > nu[i] for i in range(len(nu))):
        return 0
    cells = [(i, j) for i in range(len(nu)) for j in range(nu[i] - 1, L[i] - 1, -1)]
    # reading order: rows top to bottom, each row right to left
    T = {}
    count = 0
    used = [0] * (len(mu) + 1)

    def rec(t):
        nonlocal count
        if t == len(cells):
            if all(used[a + 1] == mu[a] for a in range(len(mu))):
                count += 1
            return
        i, j = cells[t]
        for a in range(1, len(mu) + 1):
            if used[a] == mu[a - 1]:
                continue
            if a > 1 and used[a] + 1 > used[a - 1]:
                continue  # lattice
            if (i, j + 1) in T and T[(i, j + 1)] < a:
                continue  # row weakly increasing
            if (i - 1, j) in T and T[(i - 1, j)] >= a:
                continue  # column strict
            if (i - 1, j) not in T and i > 0 and j < L[i - 1]:
                pass  # above is in lam: fine
            T[(i, j)] = a
            used[a] += 1
            rec(t + 1)
            used[a] -= 1
            del T[(i, j)]
    rec(0)
    return count


# ---------------------------------------------------------------- main
def main():
    for n in range(1, NMAX + 1):
        cols = colourings(n)
        p123 = puzzles_123(n)
        p0110 = puzzles_0110(n)
        arrs = arrays_direct(n)
        key = lambda lab: tuple(sorted(lab.items()))
        set123 = {key(p) for p in p123}
        # script-P: colourings -> 1/2/3 puzzles, bijective
        img = [key(script_P(n, c)) for c in cols]
        assert len(set(img)) == len(img) == len(set123) and set(img) == set123
        # script-T: 1/2/3 puzzles -> arrays, bijective, boundary preserved
        imgT = {}
        for p in p123:
            a = script_T(n, p)
            assert a not in imgT
            imgT[a] = p
            assert a[n - 1] == boundary(n, p)
        assert set(imgT) == set(arrs) and len(arrs) == len(p123)
        # Knutson relabelling: bijection onto 0/1/10 puzzles (per boundary by construction)
        set0110 = {key(p) for p in p0110}
        imgK = {key(knutson(p)) for p in p123}
        assert imgK == set0110 and len(p0110) == len(p123)
        # ABW Conj A.3: |T_{3,n}| = (1/4) * #proper 4-colourings  (we fixed base colour 0)
        print(f"n={n}: |T_3,n| = {len(arrs)} = |P_n| = |C_n| = |0/1/10| ; maps bijective")

        # Props 5.6 / 5.7 under their boundary hypotheses
        hyp = 0
        for p in p123:
            lft, rgt, bot = boundary(n, p)
            if not (set(lft) <= {2, 3} and set(bot) <= {1, 3}):
                continue
            hyp += 1
            a = script_T(n, p)
            k = knutson(p)
            nd, nn = not has_up_101010(n, k), not has_down_101010(n, k)
            assert nd == avoids_delta_c(n, a) == avoids_delta_d(n, a), (n, a)
            assert nn == avoids_nabla_c(n, a) == avoids_nabla_d(n, a), (n, a)
        print(f"   Props 5.6/5.7 (a)<->(c)<->(d) checked on {hyp} arrays")

        # LR check for 0/1 boundaries (lambda1 in {2,3}, lambda2 in {1,2}, lambda3 in {1,3})
        counts = Counter()
        for p in p123:
            lft, rgt, bot = boundary(n, p)
            if not (set(lft) <= {2, 3} and set(rgt) <= {1, 2} and set(bot) <= {1, 3}):
                continue
            a = script_T(n, p)
            if avoids_delta_c(n, a) and avoids_nabla_c(n, a):
                counts[boundary(n, knutson(p))] += 1
        nz = 0
        words01 = list(itertools.product('01', repeat=n))
        for words in itertools.product(words01, words01, words01):
            x1, x2, x3 = (''.join(w) for w in words)
            c = counts.get((tuple(x1), tuple(x2), tuple(x3)), 0)
            same = x1.count('0') == x2.count('0') == x3.count('0')
            lr = lr_coefficient(partition_of(x1), partition_of(x2), partition_of(x3[::-1])) if same else 0
            assert c == lr, (x1, x2, x3, c, lr)
            nz += lr > 0
        print(f"   KT/LR: puzzle counts = c^nu_(lam,mu) for all {2 ** (3 * n)} 0/1 boundary triples"
              f" ({nz} nonzero)")

    # ----------------------------------------------------------- figure example
    n = 3
    cands = []
    for col in colourings(n):
        p = script_P(n, col)
        lft, rgt, bot = boundary(n, p)
        if not (set(lft) <= {2, 3} and set(rgt) <= {1, 2} and set(bot) <= {1, 3}):
            continue
        a = script_T(n, p)
        if not (avoids_delta_c(n, a) and avoids_nabla_c(n, a)):
            continue
        k = knutson(p)
        faces = up_faces(n) + down_faces(n)
        kinds = Counter()
        for f in faces:
            s = sorted(k[e] for e in f)
            kinds['0' if s == ['0'] * 3 else '1' if s == ['1'] * 3 else 'rh'] += 1
        xi = boundary(n, k)
        lam, mu, nu = partition_of(''.join(xi[0])), partition_of(''.join(xi[1])), partition_of(''.join(xi[2])[::-1])
        if kinds['0'] and kinds['1'] and kinds['rh'] and lam and mu:
            cands.append((kinds['rh'], lam, mu, nu, col, p, a, k))
    print(f"\nheight-3 candidates (rhombus + both triangles, lam,mu nonempty): {len(cands)}")
    for c in cands:
        print("  rhombus-halves", c[0], "lam", c[1], "mu", c[2], "nu", c[3],
              "LR", lr_coefficient(c[1], c[2], c[3]))
    return cands


def show(n, col, p, a, k):
    print("array rows k=n..1 (T1 | T2 | T3):")
    for row in reversed(a):
        print("   ", row)
    print("colours:", {v: col[v] for v in vertices(n)})
    print("1/2/3 labels:", {e: p[e] for e in edges(n)})
    print("0/1/10 labels:", {e: k[e] for e in edges(n)})
    print("boundary 1/2/3:", boundary(n, p), " 0/1/10:", boundary(n, k))


if __name__ == '__main__':
    cands = main()
    pick = [c for c in cands if c[1] == (1,) and c[2] == (1,)]
    for c in pick:
        print("\n=== example lam", c[1], "mu", c[2], "nu", c[3])
        show(3, c[4], c[5], c[6], c[7])

"""Brute-force check of the worked parking-function example for the SymCat page
parking-functions (section parkingFunctionsLabeledDyck).

Rules and their sources:
  * Parking process and parking functions: the definition at the top of
    tex-source/parking-functions.tex (car i tries spot a_i, then moves right).
  * Labelled Dyck path: same page, section parkingFunctionsLabeledDyck, and the
    column construction of section preferenceFunctions: the cars a^{-1}(i) are
    written in column i, increasing from bottom to top, the j-th car written
    sits in row j, and the North steps are immediately left of the cars.
  * Area: shuffleAndDelta.tex, label preferenceFunctionArea: for a Dyck path,
    the number of full cells between the path and the diagonal, i.e.
    sum_j a_j where a_j is the diagonal (row - 1 - column offset) of row j.
  * Dinv: parking-functions.tex, label preferenceFunctionDinvStatistic
    (Haglund, q,t-Catalan book, Def. 5.1): pairs of rows i < j with
    a_i = a_j and car_i < car_j (primary), or a_i = a_j + 1 and
    car_i > car_j (secondary), plus the number of cars strictly below the
    diagonal (zero for parking functions).
  * Reading word: diagonals from the highest down, each read from top to
    bottom (preferenceFunctionReadingWord).

Checks: the example's parking outcome, path, area sequence, area, dinv pairs,
reading word; the page's existing square-path example f=(5,2,5,2,2,3)
(rw 365142, dinv 4); the counts (n+1)^(n-1); and the q,t-symmetry of
sum_{PF(n)} q^dinv t^area for n <= 5 (a consequence of the shuffle theorem,
cf. diagonalHarmonics.tex), which tests the dinv/area implementation.

Python 3 standard library only; deterministic.
"""
from itertools import product
from collections import Counter
import sys


def park(a):
    """Return spot -> car (1-based) or None if some car fails."""
    n = len(a)
    spot = {}
    for car, pref in enumerate(a, start=1):
        s = pref
        while s <= n and s in spot:
            s += 1
        if s > n:
            return None
        spot[s] = car
    return spot


def is_parking_function(a):
    b = sorted(a)
    return all(b[i] <= i + 1 for i in range(len(b)))


def rows_of(a):
    """List of (car, column) for rows 1..n: column i (1-based) holds a^{-1}(i)
    increasing upwards."""
    n = len(a)
    rows = []
    for col in range(1, n + 1):
        for car in sorted(c for c in range(1, n + 1) if a[c - 1] == col):
            rows.append((car, col))
    return rows


def path_word(a):
    """North/East word of the path; the North step of row j is at x = col-1."""
    n = len(a)
    word, x = [], 0
    for (car, col) in rows_of(a):
        while x < col - 1:
            word.append("e")
            x += 1
        word.append("n")
    word += ["e"] * (n - x)
    return "".join(word)


def area_sequence(a):
    """Diagonal index of each row: (row - 1) - (col - 1)."""
    return [j - (col - 1) for j, (car, col) in enumerate(rows_of(a))]


def dinv_data(a):
    rows = rows_of(a)
    d = area_sequence(a)
    cars = [car for car, _ in rows]
    primary, secondary = [], []
    candidates = 0
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            if d[i] == d[j]:
                candidates += 1
                if cars[i] < cars[j]:
                    primary.append((cars[i], cars[j]))
            elif d[i] == d[j] + 1:
                candidates += 1
                if cars[i] > cars[j]:
                    secondary.append((cars[i], cars[j]))
    below = sum(1 for x in d if x < 0)
    return primary, secondary, below, candidates


def dinv(a):
    p, s, b, _ = dinv_data(a)
    return len(p) + len(s) + b


def area(a):
    d = area_sequence(a)
    return sum(d) if min(d) >= 0 else None


def reading_word(a):
    rows = rows_of(a)
    d = area_sequence(a)
    order = sorted(range(len(rows)), key=lambda j: (-d[j], -j))
    return "".join(str(rows[j][0]) for j in order)


EXAMPLE = (2, 5, 1, 1, 3)


def main():
    ok = True
    a = EXAMPLE
    n = len(a)
    print("== Example a =", a)
    sp = park(a)
    print("is parking function:", is_parking_function(a), sp is not None)
    print("spots 1..n ->cars:", [sp[s] for s in range(1, n + 1)])
    final = {car: s for s, car in sp.items()}
    print("car: preferred -> parked:", [(c, a[c - 1], final[c]) for c in range(1, n + 1)])
    lucky = [c for c in range(1, n + 1) if a[c - 1] == final[c]]
    print("lucky cars:", lucky, " total displacement:", sum(final[c] - a[c - 1] for c in final))
    print("rows (car, column):", rows_of(a))
    print("path:", path_word(a))
    print("area sequence:", area_sequence(a), " area:", area(a))
    p, s, b, cand = dinv_data(a)
    print("primary:", p, " secondary:", s, " below:", b, " dinv:", len(p) + len(s) + b,
          " candidate pairs (= unlabelled dinv):", cand)
    print("reading word:", reading_word(a))
    expect = dict(spots=[3, 1, 4, 5, 2], path="nneneneene", area_seq=[0, 1, 1, 1, 0],
                  area=3, primary=[(4, 5), (1, 5)], secondary=[(4, 2), (5, 2)], dinv=4,
                  rw="51423", lucky=[1, 2, 3], candidates=7)
    got = dict(spots=[sp[s] for s in range(1, n + 1)], path=path_word(a),
               area_seq=area_sequence(a), area=area(a), primary=p, secondary=s,
               dinv=len(p) + len(s) + b, rw=reading_word(a), lucky=lucky,
               candidates=cand)
    for k in expect:
        if expect[k] != got[k]:
            print("MISMATCH", k, "expected", expect[k], "got", got[k])
            ok = False

    # page example on square paths
    f = (5, 2, 5, 2, 2, 3)
    print("\n== Page example f =", f, " path", path_word(f), " rw", reading_word(f),
          " dinv", dinv(f), dinv_data(f)[:3])
    ok &= path_word(f) == "ennneneennee" and reading_word(f) == "365142" and dinv(f) == 4

    # counts and symmetry
    for m in range(1, 6):
        pfs = [w for w in product(range(1, m + 1), repeat=m) if is_parking_function(w)]
        assert all((park(w) is not None) == is_parking_function(w)
                   for w in product(range(1, m + 1), repeat=m))
        dist = Counter((dinv(w), area(w)) for w in pfs)
        sym = all(dist[(x, y)] == dist[(y, x)] for (x, y) in dist)
        print(f"n={m}: #PF={len(pfs)} (=(n+1)^(n-1): {len(pfs) == (m + 1) ** (m - 1)}),"
              f" q,t-symmetric: {sym}")
        ok &= sym and len(pfs) == (m + 1) ** (m - 1)
    # page claim (Ferreri--Martinez example), n = 5, k = 3
    from itertools import combinations
    from math import comb

    def contains(perm, patt):
        k = len(patt)
        for idx in combinations(range(len(perm)), k):
            vals = [perm[i] for i in idx]
            if all((vals[x] < vals[y]) == (patt[x] < patt[y]) for x in range(k) for y in range(k)):
                return True
        return False
    m, k = 5, 3
    perms = set()
    for w in product(range(1, m + 1), repeat=m):
        sp = park(w)
        if sp is None:
            continue
        final = {car: s for s, car in sp.items()}
        if {c for c in range(1, m + 1) if w[c - 1] == final[c]} == set(range(1, k + 1)):
            perms.add(tuple(sp[s] for s in range(1, m + 1)))
    o123 = sorted("".join(map(str, q)) for q in perms if not contains(q, (1, 2, 3)))
    print("\nO_{5,3}(123):", o123, " formula:", (2 * m - 2 * k + 1) * comb(2 * k, m) // (m + 1))
    ok &= o123 == ["25143", "32514", "35142", "35214", "35241"]
    for patt in [(2, 1, 3), (2, 3, 1), (1, 3, 2)]:
        cnt = sum(1 for q in perms if not contains(q, patt))
        f = (m - k + 2) * comb(m + k - 1, k - 1) / (m + 1)
        print("O_{5,3}(%s): %d  formula: %s" % ("".join(map(str, patt)), cnt, f))
        ok &= cnt == f
    print("\nALL CHECKS PASSED" if ok else "\nSOME CHECK FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        for w in product(range(1, 7), repeat=6):
            if not is_parking_function(w):
                continue
            p, s, b, c = dinv_data(w)
            sp = park(w)
            disp = sum(1 for car in range(1, 7) if w[car - 1] != [k for k, v in sp.items() if v == car][0])
            if len(p) >= 2 and len(s) >= 1 and 3 <= area(w) <= 8 and disp >= 3 and len(set(w)) == 4:
                print(w, "area", area(w), "dinv", len(p) + len(s), "P", p, "S", s, path_word(w), "disp", disp)
    else:
        main()

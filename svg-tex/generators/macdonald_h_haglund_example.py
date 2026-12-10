"""Brute-force check of the Haglund--Haiman--Loehr (HHL) example on the SymCat
page macdonaldH (subsection macdonaldHCombinatorialFormula).

Statistics exactly as written on the page (HHL 2005, Thm. 2.2 / Def. 2.1;
Haglund, "The q,t-Catalan numbers and the space of diagonal harmonics",
Ch. 2 and App. A):
  * French notation: row r = 0 is the bottom row, of length mu_1.
  * Descent: cell u with the cell directly below it, sigma(u) > sigma(below);
    u is recorded in Des.  maj = sum_{u in Des} (leg(u) + 1), where leg(u) is
    the number of cells strictly above u in its column.
  * Attacking pairs: two cells in the same row, or cells in adjacent rows with
    the upper cell strictly to the right of the lower cell.
  * Reading order: rows from top to bottom, each row left to right.
  * Inv = attacking pairs (u, v), u before v in reading order, sigma(u) > sigma(v).
    inv = |Inv| - sum_{u in Des} arm(u), arm(u) = cells strictly right of u.
  * H~_mu = sum_sigma q^inv t^maj x^sigma  (the page's formula).

Checks performed (all printed):
  1. The single filling of mu = 332 used in the worked example: its descents,
     legs, arms, attacking pairs, inversions, maj and inv.
  2. The six standard fillings of mu = 21 and the sum of q^inv t^maj, which is
     <H~_21, h_111> = 1 + 2q + 2t + qt.
  3. The Schur expansion of H~_mu for mu = 21 and all mu |- 4, obtained from the
     monomial coefficients via the Kostka matrix (SSYT counted by brute force);
     H~_21 = s_3 + (q+t) s_21 + qt s_111.
  4. Garsia--Haiman normalisations <H~_mu, s_{n-1,1}> = B_mu - 1 and
     <H~_mu, s_{1^n}> = t^{n(mu)} q^{n(mu')}, with B_mu = sum q^{col} t^{row};
     these are the quantities macdonald_b_eigenvalue / nabla_eigenvalue in
     /workspace/rust/sym-poly/sym/src/macdonald.rs (cells (row, col), q^col t^row).
  5. Comparison with the table on the current page (rows read as H~_lambda).

Python 3 standard library only; deterministic.
"""
from itertools import permutations
from collections import defaultdict
import sys


# ---------- small polynomial helpers: dict {(qdeg, tdeg): coeff} ----------
def padd(a, b, s=1):
    out = defaultdict(int, a)
    for k, v in b.items():
        out[k] += s * v
    return {k: v for k, v in out.items() if v}


def pscale(a, c):
    return {k: c * v for k, v in a.items() if c * v}


def pstr(p):
    if not p:
        return "0"
    terms = []
    for (a, b), c in sorted(p.items(), key=lambda kv: (kv[0][0] + kv[0][1], kv[0])):
        mono = ""
        if a:
            mono += "q" + (f"^{a}" if a > 1 else "")
        if b:
            mono += "t" + (f"^{b}" if b > 1 else "")
        if mono == "":
            terms.append(str(c))
        else:
            terms.append((str(c) if c != 1 else "") + mono)
    return " + ".join(terms)


# ---------- shapes and statistics ----------
def cells(mu):
    """French cells (row, col), row 0 at the bottom with mu[0] cells."""
    return [(r, c) for r, length in enumerate(mu) for c in range(length)]


def conj(mu):
    return [sum(1 for p in mu if p > j) for j in range(mu[0])] if mu else []


def leg(mu, u):
    r, c = u
    return sum(1 for rr in range(r + 1, len(mu)) if mu[rr] > c)


def arm(mu, u):
    r, c = u
    return mu[r] - c - 1


def reading_key(u):
    return (-u[0], u[1])


def attacking_pairs(mu):
    """All attacking pairs (u, v) with u before v in reading order."""
    cs = cells(mu)
    out = []
    for u in cs:
        for v in cs:
            if reading_key(u) >= reading_key(v):
                continue
            same_row = u[0] == v[0]
            # u is read first, so u is in the upper row when rows differ.
            adjacent = (u[0] == v[0] + 1) and (u[1] > v[1])
            if same_row or adjacent:
                out.append((u, v))
    return out


def stats(mu, sigma):
    """sigma: dict cell -> positive integer.  Returns a dict of all data."""
    des = [u for u in cells(mu) if u[0] >= 1 and sigma[u] > sigma[(u[0] - 1, u[1])]]
    maj = sum(leg(mu, u) + 1 for u in des)
    att = attacking_pairs(mu)
    inv_pairs = [(u, v) for (u, v) in att if sigma[u] > sigma[v]]
    armsum = sum(arm(mu, u) for u in des)
    inv = len(inv_pairs) - armsum
    assert inv >= 0
    return dict(des=des, maj=maj, att=att, inv_pairs=inv_pairs, armsum=armsum, inv=inv)


def n_of(mu):
    return sum(i * p for i, p in enumerate(mu))


# ---------- symmetric-function bookkeeping ----------
def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def multiset_perms(content_word):
    return sorted(set(permutations(content_word)))


def monomial_coeff(mu, content):
    """Coefficient of x^content in H~_mu, content a partition."""
    word = [i + 1 for i, m in enumerate(content) for _ in range(m)]
    cs = cells(mu)
    total = {}
    for w in multiset_perms(word):
        sigma = dict(zip(cs, w))
        s = stats(mu, sigma)
        total = padd(total, {(s["inv"], s["maj"]): 1})
    return total


def kostka(lam, content):
    """Number of SSYT of shape lam (English) and content `content`, brute force."""
    word = [i + 1 for i, m in enumerate(content) for _ in range(m)]
    shape_cells = [(r, c) for r, length in enumerate(lam) for c in range(length)]
    count = 0
    for w in multiset_perms(word):
        T = dict(zip(shape_cells, w))
        ok = all(T[(r, c)] <= T[(r, c + 1)] for (r, c) in shape_cells if (r, c + 1) in T)
        ok = ok and all(T[(r, c)] < T[(r + 1, c)] for (r, c) in shape_cells if (r + 1, c) in T)
        count += ok
    return count


def schur_expansion(mu):
    n = sum(mu)
    parts = list(partitions(n))  # dominance-compatible (lex decreasing) order
    mono = {lam: monomial_coeff(mu, lam) for lam in parts}
    # m-coefficient of nu = sum_lambda c_lambda K_{lambda, nu}; solve top-down.
    coeffs = {}
    for nu in parts:
        rest = mono[nu]
        for lam in parts:
            if lam == nu:
                break
            k = kostka(lam, nu)
            if k:
                rest = padd(rest, pscale(coeffs[lam], k), -1)
        coeffs[nu] = rest  # K_{nu,nu} = 1
    return coeffs


def swap(p):
    return {(b, a): c for (a, b), c in p.items()}


def parse_qt(s):
    """Parse strings like 'q t^2+q t+t^3' from the page table."""
    p = {}
    for term in s.replace(" ", "*").split("+"):
        term = term.strip("*")
        a = b = 0
        coeff = 1
        for f in term.split("*"):
            if not f:
                continue
            if f[0] == "q":
                a += int(f[2:]) if "^" in f else 1
            elif f[0] == "t":
                b += int(f[2:]) if "^" in f else 1
            else:
                coeff *= int(f)
        p = padd(p, {(a, b): coeff})
    return p


PAGE_TABLE = {  # rows of the n = 4 table on the page (corrected 2026-12-10)
    (4,): ["1", "q^3+q^2+q", "q^4+q^2", "q^5+q^4+q^3", "q^6"],
    (3, 1): ["1", "q^2+q+t", "q^2+q t", "q^3+q^2 t+q t", "q^3 t"],
    (2, 2): ["1", "q t+q+t", "q^2+t^2", "q^2 t+q t^2+q t", "q^2 t^2"],
    (2, 1, 1): ["1", "q+t^2+t", "q t+t^2", "q t^2+q t+t^3", "q t^3"],
    (1, 1, 1, 1): ["1", "t^3+t^2+t", "t^4+t^2", "t^5+t^4+t^3", "t^6"],
}


def main():
    ok = True
    # ---- 1. the worked filling of 332 ----
    mu = (3, 3, 2)
    rows_bottom_up = [(3, 8, 1), (6, 2, 7), (5, 4)]  # chosen filling, see VERIFY.md
    sigma = {(r, c): rows_bottom_up[r][c] for r in range(3) for c in range(mu[r])}
    s = stats(mu, sigma)
    print("== Worked filling of mu = 332 (French, rows bottom-up):", rows_bottom_up)
    print("attacking pairs:", len(s["att"]))
    for (u, v) in s["att"]:
        print("   ", u, v, sigma[u], sigma[v], "INV" if sigma[u] > sigma[v] else "")
    for u in s["des"]:
        print("descent at", u, "entry", sigma[u], "over", sigma[(u[0] - 1, u[1])],
              "leg", leg(mu, u), "arm", arm(mu, u))
    print("|Inv| =", len(s["inv_pairs"]), " arm sum =", s["armsum"],
          " inv =", s["inv"], " maj =", s["maj"])
    expected = dict(att=11, Inv=5, armsum=2, inv=3, maj=4)
    got = dict(att=len(s["att"]), Inv=len(s["inv_pairs"]), armsum=s["armsum"],
               inv=s["inv"], maj=s["maj"])
    print("matches snippet:", got == expected)
    ok &= got == expected

    # ---- 2. standard fillings of 21 ----
    mu = (2, 1)
    print("\n== Standard fillings of mu = 21 (bottom row a b, top cell c)")
    total = {}
    for w in permutations([1, 2, 3]):
        sigma = {(0, 0): w[0], (0, 1): w[1], (1, 0): w[2]}
        s = stats(mu, sigma)
        print("  a b c =", w, " inv =", s["inv"], " maj =", s["maj"])
        total = padd(total, {(s["inv"], s["maj"]): 1})
    print("sum =", pstr(total))
    # snippet order: \ytableaushort{c,ab} lists the top cell c, then the bottom row a b
    snippet = [("1", "23"), ("2", "31"), ("1", "32"), ("3", "12"), ("2", "13"), ("3", "21")]
    want_w = [(0, 0), (1, 0), (1, 0), (0, 1), (0, 1), (1, 1)]  # 1, q, q, t, t, qt
    got_w = []
    for top, bottom in snippet:
        sigma = {(0, 0): int(bottom[0]), (0, 1): int(bottom[1]), (1, 0): int(top)}
        st = stats(mu, sigma)
        got_w.append((st["inv"], st["maj"]))
    print("snippet weights (inv, maj):", got_w, got_w == want_w)
    ok &= got_w == want_w
    ok &= total == {(0, 0): 1, (1, 0): 2, (0, 1): 2, (1, 1): 1}

    # ---- 3./4. Schur expansions ----
    for n in (3, 4):
        for mu in partitions(n):
            ex = schur_expansion(mu)
            print(f"\nH~_{''.join(map(str, mu))} =",
                  " + ".join(f"({pstr(c)}) s_{''.join(map(str, lam))}"
                             for lam, c in ex.items() if c))
            # Garsia--Haiman checks
            B = {}
            for (r, c) in cells(mu):
                B = padd(B, {(c, r): 1})
            hook = (n - 1, 1) if n > 1 else None
            ok_b = ex[hook] == padd(B, {(0, 0): 1}, -1)
            T = {(n_of(conj(list(mu))), n_of(mu)): 1}
            ok_t = ex[tuple([1] * n)] == T
            print("   <.,s_(n-1,1)> = B_mu - 1:", ok_b, "  <.,s_1^n> = t^n(mu) q^n(mu'):", ok_t)
            ok &= ok_b and ok_t
            if mu == (2, 1):
                want = {(3,): {(0, 0): 1}, (2, 1): {(1, 0): 1, (0, 1): 1},
                        (1, 1, 1): {(1, 1): 1}}
                print("   H~_21 = s3 + (q+t)s21 + qt s111:", ex == want)
                ok &= ex == want
            if n == 4:
                # specialisation q=1, t=0 against h_mu and h_mu'
                spec = {lam: sum(v for (a, b), v in c.items() if b == 0) for lam, c in ex.items()}
                h_mu = {lam: kostka(lam, mu) for lam in partitions(4)}
                h_conj = {lam: kostka(lam, tuple(conj(list(mu)))) for lam in partitions(4)}
                print("   H~_mu(x;1,0) == h_mu:", spec == h_mu, "  == h_mu':", spec == h_conj)
                ok &= spec == h_conj
                page = [parse_qt(x) for x in PAGE_TABLE[mu]]
                mine = [ex[lam] for lam in partitions(4)]
                ok &= page == mine
                print("   page row equals H~_mu:", page == mine,
                      "| page row equals H~_mu with q<->t:", page == [swap(p) for p in mine],
                      "| page row equals H~_mu':", page == [
                          c for c in schur_expansion(tuple(conj(list(mu)))).values()])
    # ---- 6. qt-Kostka symmetry on the page (section macdonaldHqtKostka) ----
    def inv_scale(p, mu):
        A, B = n_of(conj(list(mu))), n_of(mu)  # q^{n(mu')} t^{n(mu)}
        return {(A - a, B - b): c for (a, b), c in p.items()}
    K = {mu: schur_expansion(mu) for mu in partitions(4)}
    good = all(K[mu][tuple(conj(list(lam)))] == inv_scale(K[mu][lam], mu)
               for mu in K for lam in K[mu])
    page_version = all(K[mu][tuple(conj(list(lam)))] == inv_scale(K[mu][tuple(conj(list(lam)))], mu)
                       for mu in K for lam in K[mu])
    print("\nK~_{lam',mu}(q,t) = t^n(mu) q^n(mu') K~_{lam,mu}(1/q,1/t):", good)
    print("page version K~_{lam',mu}(q,t) = t^n(mu) q^n(mu') K~_{lam',mu}(1/q,1/t):", page_version)
    ok &= good
    print("\nALL CHECKS PASSED" if ok else "\nSOME CHECK FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

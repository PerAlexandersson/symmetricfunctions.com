#!/usr/bin/env python3
"""Hall polynomials versus subgroup counts, for hallLittlewood.tex.

Checks (stdlib only, deterministic):
  1. Hall--Littlewood P in N variables from the branching rule stated on the
     page (skew P with psi_{lambda/mu}(t) = prod over i with
     m_i(mu) = m_i(lambda)+1 of (1 - t^{m_i(mu)}); Macdonald1995 III (5.8')).
     Side check: the page's example P_221.
  2. Structure constants f^lambda_{mu nu}(t) of P_mu P_nu = sum f P_lambda
     (the page's c^lambda_{mu nu}(t)), by triangular expansion in the
     monomial basis.
  3. Macdonald's Hall polynomial
       g^lambda_{mu nu}(t) = t^{n(lambda)-n(mu)-n(nu)} f^lambda_{mu nu}(1/t)
     (Macdonald1995 III (3.6)), with n(lambda) = sum (i-1) lambda_i.
  4. Brute force: all subgroups H of G = Z/p^l1 + ... for every lambda with
     |lambda| <= 4 (p = 2, 3) and |lambda| = 5 (p = 2); type of H and of
     G/H from |H[p^k]| and |(G/H)[p^k]| (the type mu satisfies
     log_p |H[p^k]| = mu'_1 + ... + mu'_k).  Compares counts with g(p) and
     with f(p).
  5. Nonnegativity claims on the page (Butler--Hales, Maley) for g and f,
     |lambda| <= 6.
  6. Writes hlSubgroupLatticeZ4Z2.tex: the subgroup lattice of Z/4 + Z/2.

Run: python3 hlSubgroupLattice.py
"""
import itertools
import os
from collections import Counter, defaultdict

# ---------------------------------------------------------------- partitions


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


def mult(lam, i):
    return sum(1 for x in lam if x == i)


def n_stat(lam):
    return sum(i * x for i, x in enumerate(lam))


def name(lam):
    return "".join(map(str, lam)) if lam else "()"

# ------------------------------------------------- polynomials in t (dicts)


def padd(a, b, s=1):
    r = dict(a)
    for e, c in b.items():
        r[e] = r.get(e, 0) + s * c
        if r[e] == 0:
            del r[e]
    return r


def pmul(a, b):
    r = defaultdict(int)
    for e1, c1 in a.items():
        for e2, c2 in b.items():
            r[e1 + e2] += c1 * c2
    return {e: c for e, c in r.items() if c}


def pstr(a):
    if not a:
        return "0"
    out = []
    for e in sorted(a):
        c = a[e]
        mon = "" if e == 0 else ("t" if e == 1 else "t^%d" % e)
        if mon and abs(c) == 1:
            out.append(("-" if c < 0 else "+") + mon)
        else:
            out.append("%+d%s" % (c, mon))
    s = "".join(out)
    return s[1:] if s[0] == "+" else s


def peval(a, x):
    return sum(c * x ** e for e, c in a.items())


ONE = {0: 1}

# ------------------------------------------ Hall--Littlewood P via branching


def psi(lam, mu):
    """psi_{lam/mu}(t) for a horizontal strip lam/mu (page's formula)."""
    r = ONE
    for i in range(1, (lam[0] if lam else 0) + 1):
        if mult(mu, i) == mult(lam, i) + 1:
            r = pmul(r, {0: 1, mult(mu, i): -1})
    return r


def horizontal_strips_below(lam):
    """All mu with lam/mu a horizontal strip: lam_{i+1} <= mu_i <= lam_i."""
    ranges = [range(lam[i + 1] if i + 1 < len(lam) else 0, lam[i] + 1)
              for i in range(len(lam))]
    for mu in itertools.product(*ranges):
        yield tuple(x for x in mu if x > 0)


_cache = {}


def p_coeff(lam, alpha):
    """Coefficient of x^alpha in P_lam(x_1..x_len(alpha); t)."""
    key = (lam, tuple(alpha))
    if key in _cache:
        return _cache[key]
    if not alpha:
        res = ONE if not lam else {}
    else:
        res = {}
        last = alpha[-1]
        for mu in horizontal_strips_below(lam):
            if sum(lam) - sum(mu) == last and len(mu) <= len(alpha) - 1:
                res = padd(res, pmul(psi(lam, mu), p_coeff(mu, alpha[:-1])))
    _cache[key] = res
    return res


def p_monomial(lam, gamma):
    """Coefficient of m_gamma in P_lam (gamma a partition)."""
    if sum(gamma) != sum(lam):
        return {}
    return p_coeff(lam, gamma)


def compositions_split(gamma):
    """All (alpha, beta) with alpha + beta = gamma entrywise."""
    for alpha in itertools.product(*[range(g + 1) for g in gamma]):
        yield alpha, tuple(g - a for g, a in zip(gamma, alpha))


def sorted_part(c):
    return tuple(sorted((x for x in c if x > 0), reverse=True))


def product_expansion(mu, nu):
    """f^lam_{mu nu}(t) for all lam, from P_mu P_nu = sum f P_lam."""
    n = sum(mu) + sum(nu)
    parts = list(partitions(n))  # reverse lexicographic: largest first
    prod = {}
    for gamma in parts:
        c = {}
        for a, b in compositions_split(gamma):
            pa, pb = sorted_part(a), sorted_part(b)
            if sum(pa) == sum(mu) and sum(pb) == sum(nu):
                ca = p_monomial(mu, pa)
                if ca:
                    c = padd(c, pmul(ca, p_monomial(nu, pb)))
        prod[gamma] = c
    f = {}
    for gamma in parts:  # leading terms first
        c = prod[gamma]
        for lam, flam in f.items():
            c = padd(c, pmul(flam, p_monomial(lam, gamma)), -1)
        if c:
            f[gamma] = c
    return f


def f_poly(lam, mu, nu):
    return product_expansion(mu, nu).get(lam, {})


def g_poly(lam, mu, nu):
    f = f_poly(lam, mu, nu)
    if not f:
        return {}
    d = n_stat(lam) - n_stat(mu) - n_stat(nu)
    g = {d - e: c for e, c in f.items()}
    assert min(g) >= 0, (lam, mu, nu, f)
    return g

# --------------------------------------------- brute-force subgroup lattice


def group_elements(lam, p):
    return list(itertools.product(*[range(p ** a) for a in lam]))


def add(x, y, mods):
    return tuple((a + b) % m for a, b, m in zip(x, y, mods))


def scal(k, x, mods):
    return tuple((k * a) % m for a, m in zip(x, mods))


def closure(gens, mods):
    zero = tuple(0 for _ in mods)
    H = {zero}
    frontier = [zero]
    while frontier:
        new = []
        for h in frontier:
            for g in gens:
                s = add(h, g, mods)
                if s not in H:
                    H.add(s)
                    new.append(s)
        frontier = new
    return frozenset(H)


def all_subgroups(lam, p):
    mods = [p ** a for a in lam]
    G = group_elements(lam, p)
    zero = tuple(0 for _ in mods)
    start = frozenset({zero})
    seen = {start}
    todo = [start]
    while todo:
        H = todo.pop()
        for g in G:
            if g not in H:
                K = closure(list(H) + [g], mods) if len(H) < 64 else \
                    closure(_gens_of(H, mods) + [g], mods)
                if K not in seen:
                    seen.add(K)
                    todo.append(K)
    return seen


def _gens_of(H, mods):
    gens, cur = [], closure([], mods)
    for h in sorted(H):
        if h not in cur:
            gens.append(h)
            cur = closure(gens, mods)
    return gens


def log_p(x, p):
    k = 0
    while x > 1:
        assert x % p == 0
        x //= p
        k += 1
    return k


def type_from_torsion_logs(logs):
    """logs[k] = log_p |A[p^k]|, k = 0..K; returns the type partition."""
    col = [logs[k] - logs[k - 1] for k in range(1, len(logs))]
    col = [c for c in col if c > 0]
    return conj(tuple(col)) if col else ()


def subgroup_type_cotype(H, G, lam, p):
    mods = [p ** a for a in lam]
    K = max(lam)
    t_logs = [log_p(sum(1 for h in H if scal(p ** k, h, mods) in {
        tuple(0 for _ in mods)}), p) for k in range(K + 1)]
    q_logs = [log_p(sum(1 for g in G if scal(p ** k, g, mods) in H) // len(H), p)
              for k in range(K + 1)]
    return type_from_torsion_logs(t_logs), type_from_torsion_logs(q_logs)

# -------------------------------------------------------------- figure


def write_lattice_figure(path, lam, p):
    mods = [p ** a for a in lam]
    G = group_elements(lam, p)
    subs = sorted(all_subgroups(lam, p), key=lambda H: (len(H), sorted(H)))
    gens = {H: _gens_of(H, mods) for H in subs}
    levels = defaultdict(list)
    for H in subs:
        levels[log_p(len(H), p)].append(H)
    info = {H: subgroup_type_cotype(H, G, lam, p) for H in subs}
    # order nodes within a level so that the picture has few crossings
    order_key = {
        frozenset(closure([(2, 0)], mods)): 0,
        frozenset(closure([(0, 1)], mods)): 1,
        frozenset(closure([(2, 1)], mods)): 2,
        frozenset(closure([(1, 0)], mods)): 0,
        frozenset(closure([(1, 1)], mods)): 1,
        frozenset(closure([(2, 0), (0, 1)], mods)): 2,
    }
    pos = {}
    for lev, Hs in levels.items():
        Hs.sort(key=lambda H: order_key.get(H, 0))
        w = len(Hs)
        for k, H in enumerate(Hs):
            pos[H] = ((k - (w - 1) / 2) * 4.6, lev * 2.6)
    covers = [(A, B) for A in subs for B in subs if A < B and
              not any(A < C < B for C in subs)]

    def gen_tex(H):
        gs = gens[H]
        if not gs:
            return r"\{0\}"
        if len(gs) == len(G) or len(H) == len(G):
            return "G"
        return r"\langle %s\rangle" % ",".join("(%d,%d)" % g for g in gs)

    lines = []
    for A, B in covers:
        lines.append(r"\draw[gray!70,line width=.7pt] (n%d) -- (n%d);"
                     % (subs.index(A), subs.index(B)))
    node_lines = []
    for H in subs:
        x, y = pos[H]
        ty, co = info[H]
        style = "hl" if (ty, co) in {((1,), (2,)), ((2,), (1,))} else "plain"
        node_lines.append(
            r"\node[%s] (n%d) at (%g,%g) {$%s$\\[1pt]{\footnotesize $%s\mid %s$}};"
            % (style, subs.index(H), x, y, gen_tex(H),
               name(ty) if ty else r"\varnothing",
               name(co) if co else r"\varnothing"))
    with open(path, "w") as f:
        f.write("% Generated by hlSubgroupLattice.py; do not edit by hand.\n")
        f.write("% Subgroup lattice of G = Z/4 + Z/2 (type 21, p = 2).  Each node\n")
        f.write("% shows generators and 'type | cotype'.  Shaded: the p = 2\n")
        f.write("% subgroups of type 1 and cotype 2, and the 2 of type 2 and\n")
        f.write("% cotype 1.\n")
        f.write(r"""\documentclass[tikz,border=4pt,11pt]{standalone}
\usepackage{amsmath,amssymb}
\definecolor{ink}{RGB}{42,52,64}
\definecolor{accent}{RGB}{26,99,111}
\begin{document}
\begin{tikzpicture}[text=ink,
  plain/.style={draw=ink,line width=.6pt,rounded corners=2pt,fill=white,
    align=center,inner sep=3pt,minimum width=2.6cm},
  hl/.style={plain,fill=accent!18,draw=accent}]
""")
        f.write("\n".join(node_lines) + "\n")
        f.write("\\begin{scope}[on background layer]\n" if False else "")
        f.write("\n".join(lines) + "\n")
        f.write("\\end{tikzpicture}\n\\end{document}\n")
    return subs, info, covers, gens


def main():
    # 1. page example
    P221 = {g: p_monomial((2, 2, 1), g) for g in partitions(5)}
    print("P_221 =", ", ".join("%s: %s" % (name(g), pstr(c))
                              for g, c in P221.items() if c))
    assert P221[(2, 2, 1)] == ONE
    assert P221[(2, 1, 1, 1)] == {0: 2, 1: -1, 2: -1}
    assert P221[(1, 1, 1, 1, 1)] == {0: 5, 1: -4, 2: -4, 3: 1, 4: 1, 5: 1}

    # 4. brute force subgroup counts
    mismatches_g = mismatches_f = total = 0
    for p, nmax in ((2, 5), (3, 4)):
        for n in range(1, nmax + 1):
            for lam in partitions(n):
                G = group_elements(lam, p)
                cnt = Counter(subgroup_type_cotype(H, G, lam, p)
                              for H in all_subgroups(lam, p))
                for mu_n in range(0, n + 1):
                    for mu in partitions(mu_n):
                        for nu in partitions(n - mu_n):
                            total += 1
                            c = cnt.get((mu, nu), 0)
                            g = peval(g_poly(lam, mu, nu), p) if mu and nu else \
                                (1 if (mu == lam and not nu) or (nu == lam and not mu) else 0)
                            f = peval(f_poly(lam, mu, nu), p) if mu and nu else g
                            mismatches_g += c != g
                            mismatches_f += c != f
    print("subgroup counts checked:", total,
          " mismatches with g(p):", mismatches_g,
          " mismatches with f(p) (page's c):", mismatches_f)
    assert mismatches_g == 0

    # the counterexample from the brief, lambda = 21
    for p in (2, 3):
        lam = (2, 1)
        G = group_elements(lam, p)
        cnt = Counter(subgroup_type_cotype(H, G, lam, p) for H in all_subgroups(lam, p))
        print("p=%d, lambda=21: #type 1 cotype 2 = %d; f = %s; g = %s"
              % (p, cnt[((1,), (2,))], pstr(f_poly(lam, (1,), (2,))),
                 pstr(g_poly(lam, (1,), (2,)))))

    # numbers quoted in the snippet
    assert product_expansion((2,), (1,)) == {(3,): ONE, (2, 1): ONE}
    assert f_poly((3, 1), (2,), (2,)) == {0: 1, 1: -1}
    assert g_poly((3, 1), (2,), (2,)) == {0: -1, 1: 1}
    for n in range(2, 7):
        for lam in partitions(n):
            for m in range(1, n):
                for mu in partitions(m):
                    for nu in partitions(n - m):
                        assert g_poly(lam, mu, nu) == g_poly(lam, nu, mu)
    print("g^lambda_{mu nu} = g^lambda_{nu mu} for |lambda| <= 6")
    print("P_2 P_1 = P_3 + P_21;  c^31_{2,2} = 1-t,  g^31_{2,2} = t-1")

    # 3. table of g for lambda = 21
    print("Hall polynomials for lambda = 21:")
    for mu, nu in [((1,), (2,)), ((2,), (1,)), ((1,), (1, 1)), ((1, 1), (1,))]:
        print("  mu=%s nu=%s f=%s g=%s g(2)=%d" % (name(mu), name(nu),
              pstr(f_poly((2, 1), mu, nu)), pstr(g_poly((2, 1), mu, nu)),
              peval(g_poly((2, 1), mu, nu), 2)))

    # 5. nonnegativity statements, |lambda| <= 6
    neg_f = []
    bh_ok = {}
    maley_g = maley_f = True
    for n in range(1, 7):
        for lam in partitions(n):
            allpos = True
            for m in range(1, n):
                for mu in partitions(m):
                    for nu in partitions(n - m):
                        f = f_poly(lam, mu, nu)
                        if not f:
                            continue
                        g = g_poly(lam, mu, nu)
                        if any(c < 0 for c in g.values()):
                            allpos = False
                        if any(c < 0 for c in f.values()):
                            neg_f.append((lam, mu, nu, pstr(f)))
                        # shift t -> t + 1
                        for poly, which in ((g, "g"), (f, "f")):
                            sh = {}
                            for e, c in poly.items():
                                sh = padd(sh, pmul({0: c}, _binom_pow(e)))
                            if any(c < 0 for c in sh.values()):
                                if which == "g":
                                    maley_g = False
                                else:
                                    maley_f = False
            bh_ok[lam] = allpos
    print("f with a negative coefficient (|lambda| <= 6):", len(neg_f),
          "e.g.", neg_f[:3])
    print("g(t+1) in N[t] for all |lambda| <= 6:", maley_g,
          "; f(t+1) in N[t]:", maley_f)
    cond_page = {lam: lam[0] - lam[-1] <= 1 for lam in bh_ok}
    cond_cons = {lam: all(lam[i] - lam[i + 1] <= 1 for i in range(len(lam) - 1))
                 for lam in bh_ok}
    print("lambda with all g in N[t]:",
          " ".join(name(l) for l in bh_ok if bh_ok[l]))
    print("  agrees with 'lambda_1 - lambda_l <= 1':", bh_ok == cond_page)
    print("  agrees with 'lambda_i - lambda_{i+1} <= 1 (i < l)':", bh_ok == cond_cons)

    # 6. figure
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
    subs, info, covers, gens = write_lattice_figure(
        os.path.join(here, "hlSubgroupLatticeZ4Z2.tex"), (2, 1), 2)
    print("Z/4 + Z/2: %d subgroups, %d covering relations" % (len(subs), len(covers)))
    for H in subs:
        print("  order %d gens %s type %s cotype %s" % (
            len(H), gens[H], name(info[H][0]), name(info[H][1])))
    tally = Counter(info.values())
    for (mu, nu), c in sorted(tally.items()):
        g = peval(g_poly((2, 1), mu, nu), 2) if mu and nu else 1
        print("  type %s cotype %s: %d subgroups, g^21_{%s,%s}(2) = %d"
              % (name(mu), name(nu), c, name(mu), name(nu), g))
        assert c == g


def _binom_pow(e):
    """(t+1)^e as a dict."""
    r = ONE
    for _ in range(e):
        r = pmul(r, {0: 1, 1: 1})
    return r


if __name__ == "__main__":
    main()

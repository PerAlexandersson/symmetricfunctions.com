"""Brute-force checks for the worked examples on the SymCat page grothendieck.

Sources of the rules (tex-source/grothendieck.tex):
  * Set-valued tableaux (section grothendieckGrassmann): every cell holds a
    nonempty set; rows weakly increase (max of a cell <= min of the cell to
    its right), columns strictly increase (max of a cell < min of the cell
    below), English notation; G^(beta)_lambda = sum_T beta^{|T|-|lambda|} x^T.
  * Operator definition (subsection grothendieckOperatorformula):
    pi_i(f) = d_i((1 - x_{i+1}) f), G_w = pi_{w^{-1} w0}(x^delta), and the
    beta-normalisation G^(beta)_w(x) = (-beta)^{-l(w)} G_w(-beta x).
  * Lenart's Schur expansion (subsection grothendieckStableSchurExpansion):
    coefficients a_{lambda mu} = increasing tableaux of shape mu/lambda,
    strictly increasing in rows and columns, row i entries <= i-1.
  * Pipe dreams (subsection grothendieckPipedreams, with y = 0) and the
    Demazure product as defined on schubert.tex (label demazureProductWord);
    the pipe-dream word reads crosses right to left in each row, rows top
    to bottom, a cross in (i,j) giving the letter i+j-1 (Knutson--Miller).

Checks:
  1. The 27 SVTs of shape 21 with entries in {1,2,3}: counts by size
     (8, 12, 6, 1), the 12 of size 4 shown in the figure, their monomials, and
     the Schur expansion of G^(beta)_21(x1,x2,x3) =
     s21 + beta(s22 + 2 s211) + 2 beta^2 s221 + beta^3 s222.
  2. The same polynomial from the operator definition for the Grassmannian
     permutation 13524 (descent at 3, shape 21), after beta-normalisation.
  3. Lenart's coefficients a_{21,mu} for mu inside 222.
  4. All pipe dreams in the staircase of size 4 with Demazure product 2143:
     the 3 reduced and 4 non-reduced ones of schubert.tex, and
     G^(beta)_2143 = x1^2+x1x2+x1x3 + beta(x1^2x2+x1^2x3+x1x2x3) + beta^2 x1^2x2x3,
     equal to the operator definition after beta-normalisation.
  5. The double version: for w0 in S_2 and S_3 the pipe-dream formula as
     printed on the page, beta^{-l} prod (beta x_i (+) y_j), against
     G_{w0}(x|y) = prod_{i+j<=n} (x_i (+) y_j) from section grothendieckDouble,
     and the corrected reading beta^{-l} prod beta (x_i (+) y_j).

Writes grothendieckSetValuedTableaux21.tex (TikZ) when called with --tikz.
Python 3 standard library only; deterministic.
"""
from itertools import combinations, permutations, product
from collections import Counter, defaultdict
from fractions import Fraction
import os
import sys

# ---------------- polynomials: dict {exponent tuple: coeff} ----------------


def padd(a, b, s=1):
    out = defaultdict(int, a)
    for k, v in b.items():
        out[k] += s * v
    return {k: v for k, v in out.items() if v}


def pmul(a, b):
    out = defaultdict(int)
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            out[tuple(x + y for x, y in zip(k1, k2))] += v1 * v2
    return {k: v for k, v in out.items() if v}


def divided_difference(f, i):
    """d_i f = (f - s_i f)/(x_i - x_{i+1}), i 0-based, monomial by monomial."""
    out = defaultdict(int)
    for e, c in f.items():
        a, b = e[i], e[i + 1]
        if a == b:
            continue
        sign = 1 if a > b else -1
        lo, hi = min(a, b), max(a, b)
        for k in range(hi - lo):
            ne = list(e)
            ne[i] = hi - 1 - k
            ne[i + 1] = lo + k
            out[tuple(ne)] += sign * c
    return {k: v for k, v in out.items() if v}


def pi_op(f, i, n):
    """pi_i f = d_i((1 - x_{i+1}) f)."""
    one = tuple([0] * n)
    xi1 = tuple(1 if j == i + 1 else 0 for j in range(n))
    return divided_difference(pmul({one: 1, xi1: -1}, f), i)


def grothendieck_by_operators(w):
    """G_w (beta = -1 convention of the page), w one-line, 1-based values."""
    n = len(w)
    memo = {}
    w0 = tuple(range(n, 0, -1))

    def G(v):
        if v in memo:
            return memo[v]
        if v == w0:
            res = {tuple(n - 1 - j for j in range(n)): 1}
        else:
            i = next(j for j in range(n - 1) if v[j] < v[j + 1])  # ascent
            u = list(v)
            u[i], u[i + 1] = u[i + 1], u[i]
            res = pi_op(G(tuple(u)), i, n)
        memo[v] = res
        return res
    return G(tuple(w))


def length(w):
    return sum(1 for i in range(len(w)) for j in range(i + 1, len(w)) if w[i] > w[j])


def beta_normalise(G, ell):
    """(-beta)^{-ell} G(-beta x): returns {(beta_power, exps): coeff}."""
    out = {}
    for e, c in G.items():
        d = sum(e)
        out[(d - ell, e)] = c * (-1) ** (d - ell)
    return out


# ---------------- set-valued tableaux of shape 21 ----------------
SETS = [frozenset(c) for k in (1, 2, 3) for c in combinations((1, 2, 3), k)]


def svt_21():
    """Cells A=(1,1), B=(1,2), C=(2,1) in English notation."""
    out = []
    for A, B, C in product(SETS, repeat=3):
        if max(A) <= min(B) and max(A) < min(C):
            out.append((A, B, C))
    return out


def monomial(T, nvars=3):
    e = [0] * nvars
    for cell in T:
        for v in cell:
            e[v - 1] += 1
    return tuple(e)


def svt_polynomial(tabs):
    out = Counter()
    for T in tabs:
        size = sum(len(c) for c in T)
        out[(size - 3, monomial(T))] += 1
    return dict(out)


# ---------------- Schur polynomials in 3 variables ----------------
def ssyt(shape, nmax):
    cells = [(r, c) for r, l in enumerate(shape) for c in range(l)]
    res = []
    for vals in product(range(1, nmax + 1), repeat=len(cells)):
        T = dict(zip(cells, vals))
        if all(T[(r, c)] <= T[(r, c + 1)] for (r, c) in cells if (r, c + 1) in T) and \
           all(T[(r, c)] < T[(r + 1, c)] for (r, c) in cells if (r + 1, c) in T):
            res.append(T)
    return res


def schur3(shape):
    out = Counter()
    for T in ssyt(shape, 3):
        e = [0, 0, 0]
        for v in T.values():
            e[v - 1] += 1
        out[tuple(e)] += 1
    return dict(out)


def schur_decompose_3(poly):
    """poly: {exps: coeff} symmetric in 3 vars -> {partition: coeff}."""
    rest = dict(poly)
    out = {}
    while rest:
        lead = max(rest)  # lex-largest exponent is a partition for symmetric poly
        assert list(lead) == sorted(lead, reverse=True)
        c = rest[lead]
        lam = tuple(x for x in lead if x)
        out[lam] = c
        rest = padd(rest, {k: c * v for k, v in schur3(lam).items()}, -1)
    return out


# ---------------- Lenart increasing tableaux ----------------
def lenart_count(lam, mu):
    skew = [(r, c) for r, l in enumerate(mu) for c in range(l)
            if not (r < len(lam) and c < lam[r])]
    if not skew:
        return 1
    count = 0
    for vals in product(*[range(1, r + 1) for (r, c) in skew]):  # row r+1 -> <= r
        T = dict(zip(skew, vals))
        ok = all(T[(r, c)] < T[(r, c + 1)] for (r, c) in skew if (r, c + 1) in T) and \
            all(T[(r, c)] < T[(r + 1, c)] for (r, c) in skew if (r + 1, c) in T)
        count += ok
    return count


# ---------------- pipe dreams ----------------
def demazure_product(word, n):
    w = list(range(1, n + 1))
    for a in word:  # positions a, a+1 (1-based)
        if w[a - 1] < w[a]:
            w[a - 1], w[a] = w[a], w[a - 1]
    return tuple(w)


def pipe_dreams_with_demazure_product(w):
    n = len(w)
    cells = [(i, j) for i in range(1, n) for j in range(1, n - i + 1)]
    out = []
    for k in range(len(cells) + 1):
        for D in combinations(cells, k):
            word = [i + j - 1 for (i, j) in sorted(D, key=lambda c: (c[0], -c[1]))]
            if demazure_product(word, n) == tuple(w):
                out.append(D)
    return out


def tikz_svt_figure(tabs, path):
    """12 SVTs of size 4, two rows of six, grouped by monomial."""
    def mono_tex(e):
        s = ""
        for i, k in enumerate(e):
            if k == 1:
                s += f"x_{i + 1}"
            elif k > 1:
                s += f"x_{i + 1}^{k}"
        return s
    lines = [r"""\documentclass[tikz,border=4pt,11pt]{standalone}
\usepackage{amsmath}
\definecolor{ink}{RGB}{42,52,64}
\definecolor{second}{RGB}{26,99,111}

% The twelve set-valued tableaux of shape 21 (English notation) with entries
% in {1,2,3} and |T| = 4.  Each contributes beta x^T to G^(beta)_21; the cell
% with two entries is teal.  Sum: beta (s_22 + 2 s_211)(x1,x2,x3).
% Generated by grothendieckExample.py --tikz (do not edit by hand).

\begin{document}
\begin{tikzpicture}[text=ink,line join=round,x=0.9cm,y=0.9cm]
  \tikzset{cell/.style={draw=ink!70,line width=.6pt}}"""]
    for idx, (T, e) in enumerate(tabs):
        row, col = divmod(idx, 6)
        x0 = col * 2.55 + (0.6 if col >= 3 else 0)
        y0 = -row * 3.35
        lines.append(f"  % tableau {idx + 1}: monomial {mono_tex(e)}")
        lines.append(f"  \\begin{{scope}}[shift={{({x0:.2f},{y0:.2f})}}]")
        for (cx, cy), cellset in zip([(0, 0), (1, 0), (0, -1)], T):
            big = len(cellset) > 1
            fill = "second!18" if big else "white"
            lines.append(f"    \\filldraw[cell,fill={fill}] ({cx},{cy}) rectangle ({cx + 1},{cy + 1});")
            txt = ",".join(str(v) for v in sorted(cellset))
            font = r"\small" if big else r"\normalsize"
            lines.append(f"    \\node[font={font}] at ({cx + 0.5},{cy + 0.5}) {{${txt}$}};")
        lines.append(f"    \\node[font=\\small] at (1,-1.45) {{$\\beta {mono_tex(e)}$}};")
        lines.append("  \\end{scope}")
    lines.append(r"""\end{tikzpicture}
\end{document}""")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    ok = True
    tabs = svt_21()
    sizes = Counter(sum(len(c) for c in T) for T in tabs)
    print("#SVT(21, {1,2,3}) =", len(tabs), " by |T|:", dict(sorted(sizes.items())))
    ok &= len(tabs) == 27 and sizes == Counter({3: 8, 4: 12, 5: 6, 6: 1})

    size4 = [T for T in tabs if sum(len(c) for c in T) == 4]
    # order shown in the figure: grouped by monomial
    order = [(2, 2, 0), (2, 0, 2), (0, 2, 2), (2, 1, 1), (1, 2, 1), (1, 1, 2)]
    shown = sorted(((T, monomial(T)) for T in size4),
                   key=lambda te: (order.index(te[1]),
                                   [sorted(c) for c in te[0]]))
    for T, e in shown:
        print("  ", [sorted(c) for c in T], "beta x^", e)
    m = Counter(e for _, e in shown)
    print("monomial multiplicities of the beta-part:", dict(m))
    ok &= m == Counter({(2, 2, 0): 1, (2, 0, 2): 1, (0, 2, 2): 1,
                        (2, 1, 1): 3, (1, 2, 1): 3, (1, 1, 2): 3})

    G_svt = svt_polynomial(tabs)
    by_beta = defaultdict(dict)
    for (bp, e), c in G_svt.items():
        by_beta[bp][e] = c
    schur = {bp: schur_decompose_3(p) for bp, p in sorted(by_beta.items())}
    print("G^(beta)_21(x1,x2,x3) by beta power, Schur:", schur)
    want = {0: {(2, 1): 1}, 1: {(2, 2): 1, (2, 1, 1): 2}, 2: {(2, 2, 1): 2}, 3: {(2, 2, 2): 1}}
    ok &= schur == want

    # operator definition, Grassmannian permutation of shape 21 with descent at 3
    w = (1, 3, 5, 2, 4)
    Gw = grothendieck_by_operators(w)
    Gb = beta_normalise(Gw, length(w))
    Gb3 = {(bp, e[:3]): c for (bp, e), c in Gb.items()}
    assert all(e[3:] == (0, 0) for (_, e) in Gb)
    print("operator definition for 13524 (beta-normalised) equals SVT sum:", Gb3 == G_svt)
    ok &= Gb3 == G_svt

    # Lenart coefficients
    lam = (2, 1)
    for mu in [(2, 1), (2, 2), (2, 1, 1), (2, 2, 1), (2, 2, 2)]:
        print("  Lenart a_{21,%s} = %d" % ("".join(map(str, mu)), lenart_count(lam, mu)))
    ok &= [lenart_count(lam, mu) for mu in [(2, 2), (2, 1, 1), (2, 2, 1), (2, 2, 2)]] == [1, 2, 2, 1]

    # pipe dreams of 2143
    w = (2, 1, 4, 3)
    pds = pipe_dreams_with_demazure_product(w)
    ell = length(w)
    print("\npipe dreams with Demazure product 2143:", pds)
    want_pd = {((1, 1), (1, 3)), ((1, 1), (2, 2)), ((1, 1), (3, 1)),
               ((1, 1), (1, 3), (2, 2)), ((1, 1), (1, 3), (3, 1)), ((1, 1), (2, 2), (3, 1)),
               ((1, 1), (1, 3), (2, 2), (3, 1))}
    ok &= set(pds) == want_pd
    G_pd = Counter()
    for D in pds:
        e = [0] * 4
        for (i, j) in D:
            e[i - 1] += 1
        G_pd[(len(D) - ell, tuple(e))] += 1
    G_op = beta_normalise(grothendieck_by_operators(w), ell)
    print("G^(beta)_2143 from pipe dreams:", dict(G_pd))
    print("pipe dreams == operator definition:", dict(G_pd) == G_op)
    ok &= dict(G_pd) == G_op
    want_2143 = {(0, (2, 0, 0, 0)): 1, (0, (1, 1, 0, 0)): 1, (0, (1, 0, 1, 0)): 1,
                 (1, (2, 1, 0, 0)): 1, (1, (2, 0, 1, 0)): 1, (1, (1, 1, 1, 0)): 1,
                 (2, (2, 1, 1, 0)): 1}
    ok &= G_op == want_2143

    # double version, w0: page formula vs corrected reading.  Polynomials in
    # x_i, y_j and beta, evaluated at random-free exact rational points.
    def oplus(a, b, beta):
        return a + b + beta * a * b
    for n in (2, 3):
        cells = [(i, j) for i in range(1, n) for j in range(1, n - i + 1)]
        ell = len(cells)
        mismatch_page = mismatch_fix = 0
        for beta, xs, ys in [(Fraction(2), (Fraction(3), Fraction(5), Fraction(7)),
                              (Fraction(11), Fraction(13), Fraction(17))),
                             (Fraction(-1, 3), (Fraction(1, 2), Fraction(2), Fraction(-3)),
                              (Fraction(5), Fraction(-7, 2), Fraction(1)))]:
            target = 1
            page = Fraction(1)
            fix = Fraction(1)
            for (i, j) in cells:
                target *= oplus(xs[i - 1], ys[j - 1], beta)
                page *= oplus(beta * xs[i - 1], ys[j - 1], beta)
                fix *= beta * oplus(xs[i - 1], ys[j - 1], beta)
            page /= beta ** ell
            fix /= beta ** ell
            mismatch_page += page != target
            mismatch_fix += fix != target
        print(f"double w0, n={n}: page formula agrees with prod(x_i (+) y_j):",
              mismatch_page == 0, "| with beta(x_i (+) y_j):", mismatch_fix == 0)
        ok &= mismatch_fix == 0

    if "--tikz" in sys.argv:
        tikz_svt_figure(shown, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "grothendieckSetValuedTableaux21.tex"))
        print("wrote grothendieckSetValuedTableaux21.tex")
    print("\nALL CHECKS PASSED" if ok else "\nSOME CHECK FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

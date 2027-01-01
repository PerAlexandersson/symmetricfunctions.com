"""Check series and parallel sums and the two poset counterexamples."""

from math import comb
from .rendered import Page, match, polynomial

CRATES = {"combinatoric-core": "combinatoric-core"}
DEPENDENCIES = {"num-bigint": "0.4"}


def check_extra(work):
    """Compare every coefficient from the two auxiliary arrays."""
    for name, count in (("ferroni", 154), ("ulc", 127)):
        rows = [(work / f"{name}.{suffix}").read_text().splitlines() for suffix in ("rust", "wl")]
        if not all(len(row) == count for row in rows):
            raise ValueError(f"{name}: expected {count} coefficients from both engines")
        for i, (a, b) in enumerate(zip(*rows)):
            if not a.isdigit() or a != b:
                raise ValueError(f"{name}: coefficient {i} differs between engines")


def require(text, *tokens):
    for token in tokens:
        if token not in text:
            raise ValueError(f"missing poset term {token!r}")


def small_cases(page):
    text = page.after("posetSeriesParallelEulerian", "posetEulerianULC")
    require(text, r"W_{P\oplusQ}(t)=W_P(t)W_Q(t)",
            r"E_P(x)=x(1+x)^{n-1}W_P\!\left(\frac{x}{1+x}\right)",
            r"E_{P\sqcupQ}(x)&=E_P(x)\diamondE_Q(x)",
            r"xE_{P\oplusQ}(x)&=(1+x)E_P(x)E_Q(x)",
            r"1,2\lt3", r"theelement\(4.\)", r"\(2143\)and\(4213\)")
    w, e, u, f = match(r"inparallelgive\\\(W=([^)]+)\\\)and\\\(E=x\\diamondx=([^.]+)\."
                        r"\\\)Inseriestheygive\\\(W=([^)]+)\\\)and\\\(E=([^.]+)\.", text)
    a, b = match(r"W_\{P\\sqcupQ\}\(t\)&=([^,]+),\\\\W_\{P\\oplusQ\}\(t\)&=([^.]+)\.", text)
    c, d = match(r"E_\{P\\sqcupQ\}\(x\)&=([^,]+),\\\\E_\{P\\oplusQ\}\(x\)&=([^.]+)\.", text)
    return [{"id": name, "input": [size, covers],
             "values": {"W": polynomial(descents), "E": polynomial(onto, "x")}}
            for name, size, covers, descents, onto in [
                ("parallel2", 2, [], w, e), ("series2", 2, [[1, 2]], u, f),
                ("parallel4", 4, [[1, 3], [2, 3]], a, c),
                ("series4", 4, [[1, 3], [2, 3], [3, 4]], b, d)]]


def extract(html):
    page = Page(html)
    graded = page.after("neggersStanleyConjecture", "posetSeriesParallelEulerian")
    size = int(match(r"gradedposeton\\\((\d+)\\\)elements", graded)[0])
    x = int(match(r"at\\\(x=(-?\d+),", graded)[0])
    require(graded, r"h'(x)^2\lt{}h(x)h''(x)", "Ferroni")
    verification = page.after("ferroniOrderMaps", "posetSeriesParallelEulerian")
    require(verification, r"(j-i+1)^b-(j-i)^b", r"(j-i)^b-(j-i-1)^b",
            r"(1-t)^{176}", r"[22+m]", r"\(154\)coefficients",
            r"h(x)h''(x)-h'(x)^2\gt{}0", r"x=-4600.")
    if "2612.06502v1/source?path=main.tex" not in html:
        raise ValueError("unexpected graded poset source")
    text = page.after("posetEulerianULC", "generalizedSnakeRealRooted")
    require(text, r"chainsof\(16\)", r"antichainsof\(63\)",
            r"R\lt{}A,\qquadS\lt{}A,\qquadR\lt{}V,", r"\(158\)-elementposet",
            r"w_{125}^2\geq(252/125)w_{124}w_{126}", r"125w_{125}^2\lt{}252w_{124}w_{126}",
            r"w_{126}&=B_0,", r"w_{125}&=B_1-159B_0,", r"w_{124}&=B_2-159B_1+\binom{159}{2}B_0.")
    require(text, r"\(127\)coefficients", r"Atorder\(126\)onlythecomparisonat\(k=125\)fails",
            r"Atorder\(127\)everycomparisonholds")
    degree = int(match(r"Then\\\(d=(\d+)", text)[0])
    # Only parse sums of integer multiples of powers, never arbitrary TeX.
    powers = match(r"B_0&=(.*?),\\\\B_1&=(.*?),\\\\B_2&=(.*?)\.\\end", text)
    counts = []
    for row in powers:
        total = 0
        for term in row.replace(r"\\&\quad", "").split("+"):
            c, base, exp = match(r"^(?:(\d{1,4})\\cdot)?(\d{1,4})\^\{(\d{1,3})\}$", term)
            total += int(c or 1) * int(base)**int(exp)
        counts.append(total)
    b0, b1, b2 = counts
    top = [b0, b1 - 159*b0, b2 - 159*b1 + comb(159, 2)*b0]
    upper, lower = map(int, match(r"w_\{125}\\lt{}(\d+)w_\{126}.*?w_\{124}\\gt{}(\d+)w_\{126}", text))
    require(text, rf"125\cdot{upper}^2\lt{{}}252\cdot{lower}")
    if not (top[1] < upper*b0 and top[2] > lower*b0 and 125*upper**2 < 252*lower):
        raise ValueError("invalid bounds for the ULC comparison")
    return small_cases(page) + [
        {"id": "graded", "input": [size, x], "values": {"violates": True}},
        {"id": "unweighted", "input": [16, 63],
         "values": {"degree": degree, "top": list(map(str, top))}},
    ]

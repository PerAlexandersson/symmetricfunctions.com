"""Printed chromatic and unicellular LLT expansions on three and four vertices."""

from .rendered import Page, match, polynomial

CRATES = {"combinatoric-core": "combinatoric-core", "sym-poly-core": "sym-poly/core",
          "sym-poly-qsym": "sym-poly/qsym", "sym-poly-sym": "sym-poly/sym"}


def require(text, *tokens):
    for token in tokens:
        if text.count(token) != 1:
            raise ValueError(f"expected a single {token!r} in the coloring example")


def path(article, elementary, proof):
    x = article.after("chromaticPath011", "chromaticQuasisymmetricHistory")
    e = elementary.after("chromaticEPath011", "qtChromaticSymmetricFunction")
    require(x, r"(0,1,1)", r"1\to2\to3")
    require(e, r"(0,1,1)")
    m21, m111, s21, s111 = match(
        r"&=([^\\]+)\\,\\monomial_\{21\}\+\(([^)]+)\)\\,\\monomial_\{111\}\\\\"
        r"&=([^\\]+)\\,\\schurS_\{21\}\+\(([^)]+)\)\\,\\schurS_\{111\}\.", x)
    e3, e21 = match(
        r"\(([^()]+)\)\\,\\elementaryE_3\(\\xvec\)\+([^\\]+)\\,\\elementaryE_\{21\}", e)
    values = {"m21": m21, "m111": m111, "s21": s21, "s111": s111, "e3": e3, "e21": e21}
    rows = {k: polynomial(v, "q") for k, v in values.items()}

    # The orientation proof computes the same two coefficients at q=1.
    text = proof.after("twoColorsPath")
    require(text, r"1\to2\to3", r"b_{(3)}(D)=0", r"b_{(2,1)}(D)=1",
            r"b_{(1,1,1)}(D)&=\frac{1}{w_{21}w_{32}w_{13}w_{31}}")
    total, = match(r"2\\cdot2\\cdot\\frac12\\cdot\\frac32=(\d+)", text)
    three, two_one = match(
        r"\\chrom_G\(\\xvec\)=(\d+)\\elementaryE_3\(\\xvec\)"
        r"\+(\d*)\\elementaryE_\{21\}\(\\xvec\)\.", text)
    if int(total) != int(three) or (int(three), int(two_one or 1)) != (
            sum(rows["e3"]), sum(rows["e21"])):
        raise ValueError("the path expansion at q=1 disagrees with the orientation proof")
    return {"id": "path", "input": [0, 1, 1], "values": rows}


def triangle(elementary):
    text = elementary.after("chromaticETriangleLeaf")
    require(text, r"(0,1,2,1)", r"(1+t)\sum_{r=1}^3t^{r-1}\bigl(r+(4-r)t\bigr)",
            r"\elementaryE_{31}=\monomial_{211}+4\monomial_{1111}",
            r"\elementaryE_4=\monomial_{1111}", r"c_4(t)&=(1+t)[4]_t.")
    ascents = match(r"fourcoloringshave\\\(([\d,]+)\\\)ascents", text)[0]
    c31 = match(r"c_\{31\}\(t\)&=([^,]+),", text)[0]
    p31, p4 = match(
        r"\\frac\{c_\{31\}\(t\)\}\{\[3\]_t!\}&=\\frac\{([^}]+)\}\{\[3\]_t\},\\\\"
        r"\\frac\{c_4\(t\)\}\{\[4\]_t!\}&=\\frac\{([^}]+)\}\{\[3\]_t\}", text)
    # Expand the displayed rank sum and (1+t)[4]_t, retaining all degrees.
    inner = [0] * 4
    for rank in range(1, 4):
        inner[rank - 1] += rank
        inner[rank] += 4 - rank

    def times_one_plus_t(row):
        return [a + b for a, b in zip([0, *row], [*row, 0])]

    counts = list(map(int, ascents.split(",")))
    if len(counts) != 4 or max(counts) > 4:
        raise ValueError("expected four ascent counts between zero and four")
    m211 = [counts.count(i) for i in range(1 + max(counts))]
    return {"id": "triangle", "input": [0, 1, 2, 1], "values": {
        "m211": m211, "m1111": times_one_plus_t(inner),
        "e31": polynomial(c31), "e4": times_one_plus_t([1] * 4),
        "p31": polynomial(p31), "p4": polynomial(p4)}}


def extract(chromatic, expansion, llt, bond, proof):
    article = Page(chromatic)
    elementary = Page(expansion)
    all_colors = Page(llt)
    cases = [path(article, elementary, Page(proof, None)), triangle(elementary)]

    fork = article.after("chromaticQuasisymmetricSymmetric")
    require(fork, r"2\gets1\to3")
    a, b = match(r"x_1\^2x_2\\\)and\\\(x_1x_2\^2\\\)aretherefore"
                 r"\\\(([^\\]+)\\\)and\\\(([^,]+),\\\)", fork)
    cases.append({"id": "fork", "input": [[1, 2], [1, 3]],
                  "values": {"M21": polynomial(a, "q"), "M12": polynomial(b, "q")}})

    model = all_colors.after("unicellularLLTPath011", "unicellularLLTLengthThree")
    a, b = match(r"\\LLT_\{011\}\(\\xvec;q\)&=\\monomial_3\+"
                 r"\(([^)]+)\)\\monomial_\{21\}\\\\&\\quad\+"
                 r"\(([^)]+)\)\\monomial_\{111\}\.", model)
    cases.append({"id": "all", "input": [0, 1, 1],
                  "values": {"m3": [1], "m21": polynomial(a, "q"), "m111": polynomial(b, "q")}})

    table = all_colors.after("unicellularLLTLengthThree").split(r"\end{aligned}", 1)[0]
    if table.count(r"\LLT_") != 4:
        raise ValueError("expected the four printed LLT rows")
    for area in ("000", "001", "011", "012"):
        a, b = match(r"\\LLT_\{" + area + r"\}\(\\xvec;q\)&=\\schurS_\{3\}\+"
                     r"([^\\]*)\\schurS_\{21\}\+([^\\]*)\\schurS_\{111\}", table)
        cases.append({"id": "llt" + area, "input": list(map(int, area)), "values": {
            "s3": [1], "s21": polynomial(a.strip("()") or "1", "q"),
            "s111": polynomial(b or "1", "q")}})

    text = Page(bond, None).after("weightedBondStar")
    require(text, r"m=78", r"(\Psi_{S_m}|_3)^2-(\Psi_{S_m}|_2)(\Psi_{S_m}|_4)",
            r"B_r=(-1)^rM_{S_r}", r"\schurS_{33}\)in",
            r"\frac{m^2(m-1)^2(m-2)(77-m)}{72}")
    a, b = match(r"&(\d+)\\binomm3\^\{\\!2\}-(\d+)\\binomm2\\binomm4", text)
    defect, = match(r"\\\]is\\\((-?\d+)\.\\\)", text)
    cases.append({"id": "star", "input": [78, 3],
                  "values": {"products": [int(a), int(b)], "s33": int(defect)}})
    return cases

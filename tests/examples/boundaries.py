"""Check small examples that distinguish two conventions or hypotheses."""

import re

from .rendered import Page, match, polynomial

CRATES = {"combinatoric-core": "combinatoric-core", "sym-poly-sym": "sym-poly/sym",
          "sym-poly-multipoly": "sym-poly/multipoly"}


def require(text, *tokens):
    for token in tokens:
        if text.count(token) != 1:
            raise ValueError(f"expected a single {token!r} in the boundary example")


def domino(source):
    text = Page(source, None).after("lltDominoSpin", "lltVertexModel")
    require(text, "k=2", r"\lambda=(3,3)", r"a\leqc", r"q^{-2}",
            r"\rho&\inv&\operatorname{spin}", "e=3")
    array, = match(r"\\hline(.+?)\\end\{array\}", text)
    inv, spin = [], []
    for weight, row in zip(["(3)", "(2,1)", "(1,1,1)"], array.split(r"\\"), strict=True):
        shape, a, b = row.split("&")
        if shape != weight:
            raise ValueError("unexpected domino weight")
        inv.append(polynomial(a, "q"))
        spin.append(polynomial(b, "q"))
    return {"id": "domino", "input": [3, 3], "values": {"inversions": inv, "spin": spin}}


def extract(llt, matroids, flags, products, snakes, parking):
    cases = [domino(llt)]
    text = Page(matroids, None).after("whitneyNumbersSecondKind", "matricubes")
    require(text, r"1,26,26,26.", r"rank\(76.", r"W_{74}(M)^2\ltW_{73}(M)W_{75}(M)")
    row = [int(match(fr"W_\{{{k}\}}\(M\)&=(\d+)", text)[0]) for k in (73, 74, 75)]
    if row[1] ** 2 >= row[0] * row[2]:
        raise ValueError("the Whitney numbers do not violate log-concavity")
    cases.append({"id": "larson", "input": [1, 26, 26, 26], "values": {"whitney": row}})

    text = Page(flags, None).after("flaggedSchurLowerBound")
    require(text, r"(2)/(1)", r"\key_{(0,1)}=x_1+x_2", r"\key_{(1,0)}=x_1,")
    sign, = match(r"x_2=\\key_\{\(0,1\)\}([+-])\\key_\{\(1,0\)\}", text)
    cases.append({"id": "flag", "input": [2, 2], "values": {"key": [1, int(sign + "1")]}})

    text = Page(products, None).after("almkvistPartitionPolynomials", "qDerangementsAndShuffles")
    require(text, r"q^{ri}", r"F_{r+1,n}", r"isoddor\(n\geq11")
    expansion, = match(r"F_\{2,2\}\(q\)=([^,]+),", text)
    cases.append({"id": "almkvist", "input": [2, 2],
                  "values": {"counts": polynomial(expansion, "q")}})

    text = Page(snakes, None).after("gtSnakesProof")
    require(text, r"\gamma(D)=(4,2)", r"\gamma(k\lambda/k\mu)=k\gamma(D)")
    row, = match(r"\\schurS_\{\(4,2,1\)/\(1\)\}=([^.]*)\.", text)
    parts = [match(r"^\\schurS_\{(\d+)\}$", term)[0] for term in row.split("+")]
    support = sorted([int(char) for char in shape] for shape in parts)
    cases.append({"id": "skew", "input": [[4, 2, 1], [1]], "values": {"support": support}})

    page = Page(parking, None)
    text = page.after("conjParkingPolytopeMagic", "parkingMagicFourteen")
    require(text, r"u_i=b_1+\dotsb+b_i-1", r"\mu_it^i(1+t)^{n-i}")
    expansion, = match(r"\\mathfrak{X}_3\(3,2,2\)\\\)is\\\(([+t^\d]+)\.", text)
    cases.append({"id": "parking3", "input": [3, 2, 2],
                  "values": {"hStar": polynomial(expansion)}})
    text = page.after("parkingMagicFourteen", "openProblemsPolymatroid")
    require(text, r"n=14", r"b_i=1", r"b_6=b_{10}=287", r"b_6=188", r"b_{10}=228")
    fractions = re.findall(r"\\mu_2=(-?)\\frac{(\d+)}{(\d+)}", text)
    if len(fractions) != 2:
        raise ValueError("expected two second magic coefficients")
    for (key, pair), (sign, num, den) in zip([("chan", [287,287]), ("schubr", [188,228])], fractions):
        cases.append({"id": key, "input": pair, "values": {"magic2": [int(sign + num), int(den)]}})
    return cases

"""Printed triangle rows and the two conventions for the final descent."""

from .rendered import Page, match, numeric_rows, polynomial

CRATES = {"combpoly": "combpoly", "sym-poly-core": "sym-poly/core"}


DEPENDENCIES = {"num-bigint": "0.4", "num-rational": "0.4"}


def require(text, *tokens):
    for token in tokens:
        if text.count(token) != 1:
            raise ValueError(f"expected a single {token!r} in the row example")


def extract(story, stirling, paths):
    page = Page(story, "array")
    recurrence = page.after("researchStoryLinrec")
    require(recurrence, r"p_n(q)=p_{n-1}(q)+3qp_{n-2}(q)-2qp_{n-3}(q)",
            r"p_0(q)=1+q", r"p_1(q)=1+3q", r"p_2(q)=1+4q+3q^2",
            r"\sum_{k=0}^\inftyp_{k}(q)t^k=\frac{(1+q)+2qt+(-2q)t^2}{1-t-3qt^2+2qt^3}")
    grid, formulas = page.tables
    numbers = numeric_rows(grid)
    polys = [polynomial(row[1], "q") for _, row in sorted(formulas.items())]
    if numbers != polys:
        raise ValueError("the coefficient rows and the q-polynomials disagree")
    cases = [{"id": f"story{i}", "input": [i], "values": {"coefficients": row}}
             for i, row in enumerate(numbers)]

    first, last = 'id="stirlingDescentRealRooted"', 'id="jacobiStirlingDescentRealRooted"'
    require(stirling, first, last)
    block = Page(stirling.split(first)[1].split(last)[0], "array")
    require("".join(block.parts), r"\cup\{2n\}", "P_1(t)=t",
            r"P_n=(2n-1)tP_{n-1}+t(1-t)P'_{n-1}", r"coefficientsof\(P_n(t)/t")
    grid, = block.tables
    for i, row in enumerate(numeric_rows(grid), 1):
        cases.append({"id": f"stirling{i}", "input": [i],
                      "values": {"coefficients": row, "withFinal": [0, *row]}})
    text = block.after("stirlingPermutationDescentPolynomial")
    require(text, r"P_0(t)=1", r"B_1=1/2", r"[m]L_n(m)=n+\sum_{j=1}^n\frac{B_j}{j}")
    n, a, b = match(r"For\\\(n=(\d+)\\\)thelinearcoefficientis\\\((-?\d+)/(\d+)\.", text)
    cases.append({"id": "comb20", "input": [int(n)], "values": {"linear": [int(a), int(b)]}})
    block = Page(paths).after("pfPathWeights", "pfSchurJacobiTrudi")
    require(block, r"weight\(5\)ifitstartsatheight\(1,\)",
            r"weight\(5\)ifitsstartinghorizontalcoordinateis\(1,\)",
            r"\begin{vmatrix}2&1\\5&2\end{vmatrix}",
            r"1+6t+5t^2=(1+t)(1+5t)")
    height = match(r"therow\\\(\((\d+),(\d+),(\d+),0,\\dotsc\)", block)
    column = match(r"therow\\\(\((\d+),(\d+),(\d+)\)\\\)", block)
    minor, = match(r"\\end\{vmatrix\}=(-?\d+)", block)
    cases.append({"id": "paths", "input": [2, 1, 5],
                  "values": {"height": list(map(int, height)),
                             "column": list(map(int, column)), "minor": int(minor)}})
    return cases

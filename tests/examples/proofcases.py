"""Read the finite graph examples separately from the claims they illustrate."""

from .rendered import Page, match, polynomial

CRATES = {"combinatoric-core": "combinatoric-core", "sym-poly-sym": "sym-poly/sym"}


def require(text, *tokens):
    for token in tokens:
        if text.count(token) != 1:
            raise ValueError(f"expected a single {token!r} in the graph example")


def balanced(source):
    text = Page(source, None).after("balancedPositroidProof", "balancedPositroidCalculation")
    require(text, r"indicatorsof\(1,7\)", r"10,11,12\)weight\(t\)",
            r"F_{10}F_{01}-F_{00}F_{11}", r"\binom{12}{2}3^{10}")
    bases, = match(r"Groupingthe\\\((\d+)\\\)bases", text)
    rows = [polynomial(match(fr"F_\{{{ij}\}}&=([\dt^+]+)[,.]", text)[0])
            for ij in ("00", "01", "10", "11")]
    k, a, b, c, d = map(int, match(
        r"=(-?\d+)\((\d+)t([+-]\d+)\)\((\d+)t([+-]\d+)\)", text))
    values = match(r"Itequals\\\((-?\d+)\\\)at\\\(t=1\\\)and\\\((-?\d+)\\\)at\\\(t=2", text)
    return {"id": "balanced", "input": [1, 7, 10, 11, 12], "values": {
        "bases": int(bases), "weights": rows, "values": list(map(int, values)),
        "delta": [k*b*d, k*(a*d+b*c), k*a*c]}}


def rook(source):
    text = Page(source, None).after("positroidRayleighBoard", "positroidRayleighComparison")
    require(text, r"\mathcalR_{666633/222}", r"indicatorsof\(4\inB\)and\(9\inB,")
    bases, = match(r"Arookmatroidwith(\d+)bases", text)
    a, b, c, d = map(int, match(
        r"\(N_\{ij\}\)_\{i,j=0\}\^1&=\\begin\{pmatrix\}(\d+)&(\d+)\\\\(\d+)&(\d+)\\end", text))
    den, = match(r"\\operatorname\{Cov\}\(i,j\)=\\frac\{[^}]+\}\{\d+\^2\}=\\frac1\{(\d+)\}", text)
    require(text, f"{b+d}/{bases}", f"{d}/{c+d}",
            fr"\frac{{{a}^2-{c}\cdot{b}}}{{{bases}^2}}")
    if a != d:
        raise ValueError("the two diagonal counts should agree")
    return {"id": "rook", "input": [4, 9], "values": {
        "bases": int(bases), "counts": [[a, b], [c, d]], "cov": [1, int(den)]}}


def extract(matroid, board, narayana, graph, signed, arrays):
    text = Page(narayana, None).after("narayanaMatchingProof", "narayanaNearMaximum")
    require(text, r"\frac{P_n(t)}{t}", "atrianglewithaleafattachedtoeachvertex")
    row, = match(r"N_4\(t\)=([\dt^+]+)\\\)", text)
    triangle = {"id": "triangle", "input": [4], "values": {"coefficients": polynomial(row)}}

    text = Page(graph, None).after("partitionGraphProof")
    single = match(r"-b_\{\(2\)\}\^\{\(3\)\}=(\d+)\\forgotten_\{\(2\)\}"
                   r"([+-]\d+)\\forgotten_\{\(1,1\)\}\.", text)
    double = match(r"\\\[(\d+)\\forgotten_\{\(2,2\)\}([+-]\d+)\\forgotten_\{\(3,1\)\}"
                   r"([+-]\d+)\\forgotten_\{\(4\)\}\.", text)
    stars = {"id": "stars", "input": [3, 4], "values": {
        "single": list(map(int, single)), "double": [*map(int, reversed(double)), 0, 0]}}
    text = Page(signed, None).after("signedSevenPath")
    require(text, r"m=4", r"f(t)&=(1+3t+t^2)^2-t(1+2t)^2")
    row, = match(r"&=([+\dt^]+)\.", text)
    path = {"id": "signed", "input": [7, 4], "values": {"coefficients": polynomial(row)}}
    text = Page(arrays, None).after("balancedArraysThree", "balancedArraysBoard")
    require(text, "d=3", "r=2")
    two, three = match(r"P_2\(q\)&=([\dq+^]+),\\\\P_3\(q\)&=([\dq+^]+)\.", text)
    marked, = match(r"qP'_3\(q\)=([\dq+^]+)\.", text)
    array = {"id": "arrays", "input": [3, 2], "values": {
        "two": polynomial(two, "q"), "three": polynomial(three, "q"),
        "marked": polynomial(marked, "q")}}
    return [balanced(matroid), rook(board), triangle, stars, path, array]

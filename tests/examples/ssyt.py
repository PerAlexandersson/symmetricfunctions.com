"""Distinguish alphabet size from stretching in the tableau examples."""

import re
from .rendered import Page, match, numeric_rows, polynomial

CRATES = {"sym-poly-core": "sym-poly/core", "sym-poly-multipoly": "sym-poly/multipoly",
          "sym-poly-sym": "sym-poly/sym"}


def require(text, *tokens):
    for token in tokens:
        if token not in text:
            raise ValueError(f"missing tableau term {token!r}")


def promotion(source):
    text = Page(source).after("cspPromotionPeriodTwo", "cspHookSSYT")
    tables = source.split('id="cspPromotionPeriodTwo"', 1)[1].split('id="cspHookSSYT"', 1)[0]
    orbit = [numeric_rows(t) for t in Page(tables, "ytableau").tables]
    shape = list(map(int, match(r"\\lambda=\(([\d,]+)\)", text)[0].split(",")))
    content = list(map(int, match(r"\\gamma=\(([\d,]+)\)", text)[0].split(",")))
    ordered = list(map(int, match(r"\\gamma\^\+=\(([\d,]+)\)", text)[0].split(",")))
    if ordered != sorted(content, reverse=True):
        raise ValueError("the Kostka index must be the sorted content")
    step = int(match(r"\\ell=(\d+)", text)[0])
    text = text.replace(r"\\&\quad", "")
    k = polynomial(match(r"K_\{\\lambda,\\gamma\^\+\}\(q\)&=([0-9+q^]+)", text)[0], "q")
    shift = int(match(r"\\\(d=(\d+)", text)[0])
    fixed = list(map(int, match(r"are\\\(\(([\d,]+)\)", text)[0].split(",")))
    return {"id": "promotion", "input": [shape, content, step],
            "values": {"K": k, "shift": shift, "fixed": fixed, "orbit": orbit}}


def extract(tableaux, problems, partitions, csp):
    page = Page(tableaux)
    straight = page.after("sytDescentRealRooted", "skewAlphabetZeros")
    cases = []
    for shape in ("22", "32"):
        name = "W_{(" + ",".join(shape) + ")}"
        row = match(re.escape(name) + r"=([0-9+t^]+)", straight)[0]
        cases.append({"id": shape, "input": [list(map(int, shape)), []],
                      "values": {"W": polynomial(row)}})
    require(straight, r"W_{(2,2)}(t)=t+t^2.", r"-1\lt-2/3\lt0=0")

    grid = Page(partitions).after("rectangularTableauGrid", "pPartitionPsiExp")
    height, width = map(int, match(r"Q=\\mathcalO\(\[(\d+)\]\\times\[(\d+)\]\)", grid))
    grid = grid.replace(r"\\&\quad", "")
    h = polynomial(match(r"h\^\*\(Q;t\)&=([0-9+t^]+)\.", grid)[0])
    shape, shift = match(r"W_\{\(([\d,]+)\)\}\(t\)=t\^(\d+)h\^\*\(Q;t\)", grid)
    if list(map(int, shape.split(","))) != [width] * height:
        raise ValueError("tableau shape does not match the grid")
    if sum(h) != int(match(r"the\\\((\d+)\\\)standardtableaux", grid)[0]):
        raise ValueError("wrong number of rectangular tableaux")
    cases.append({"id": "rectangle", "input": [[width] * height, []],
                  "values": {"h": h, "W": [0] * int(shift) + h}})
    cases.append(promotion(csp))

    skew = page.after("skewAlphabetZeros", "twoRowSkewNonrealZeros")
    require(skew, r"F(r)=\schurS_{(5,3)/(2)}(1^r)", r"(1-z)^7",
            r"\binom{r+2}{3}^2-\binom{r+5}{6}",
            r"\binom{r+2}{4}\frac{19r^2+67r+60}{30}",
            r"discriminant\(-71.", r"discriminant\(45.")
    counts = list(map(int, match(r"\\\[([\d,]+)\.\\\]", skew)[0].split(",")))
    row = match(r"W_\{\(5,3\)/\(2\)\}\(z\)=([0-9+z^]+)", skew)[0]
    cases.append({"id": "skew", "input": [[5, 3], [2]],
                  "values": {"counts": counts, "W": polynomial(row, "z")}})

    stretch = page.after("schurEhrhartRealRooted")
    summary = Page(problems).after("conjSkewSchurHStar")
    formula = r"(n+1)^2(7n^2+10n+4)"
    require(stretch, r"\lambda=(3,2)", r"\mu=(1)", r"k=3", r"\frac{1}{4}" + formula)
    require(summary, r"\lambda/\mu=(3,2)/(1)", r"k=3", r"\frac14" + formula)
    row = match(r"polynomialis\\\(([0-9+t^]+)\.", stretch)[0]
    require(summary, r"polynomial\(" + row + r"\)isreal-rooted")
    values = [(n+1)**2 * (7*n*n + 10*n + 4) // 4 for n in range(6)]
    cases.append({"id": "stretch", "input": [[3, 2], [1], 3],
                  "values": {"counts": values, "h": polynomial(row)}})
    return cases

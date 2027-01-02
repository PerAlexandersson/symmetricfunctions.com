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


def recurrence(source):
    page = Page(source)
    statement = page.after("kostkaFoulkesRecursion", "kostkaFoulkesStripExample")
    require(statement, r"1\lei\le\ell(\lambda)", r"r_i=\lambda_i-\mu_1-i+1",
            r"(-1)^{i-1}q^{r_i}B_i(q)", r"K_{\tau,\mu^{[1]}}(q)")
    text = page.after("kostkaFoulkesStripExample", "kostkaFoulkesParabolic")
    shape = list(map(int, match(r"\\lambda=\(([\d,]+)\)", text)[0].split(",")))
    size = int(match(r"\\mu=1\^(\d)", text)[0])
    counts = list(map(int, match(r"(\d+)-(\d+)=(\d+)", text)))
    rows = []
    for i, count in enumerate(counts[:2], 1):
        r = int(match(fr"r_{i}=(\d+)", text)[0])
        parts = match(fr"S_{i}&=\\{{([\d,]+)\\}}", text)[0]
        rows.append([r, [list(map(int, p)) for p in parts.split(",")], count])
    require(text, r"K_{43,1^7}(q)=q^3B_1(q)-qB_2(q)")
    expanded = text.replace(r"\\&\quad", "")
    values = polynomial(match(r"&(q\^9[0-9+q^{}]+)\.", expanded)[0], "q")
    if sum(values) != counts[2]:
        raise ValueError("the hook count must equal the evaluation at one")
    return {"id": "recurrence", "input": [shape, size], "values": {"K": values, "rows": rows}}


def swaps(source):
    text = Page(source).after("ssytSwapContent", "ssytSwapMatrices")
    require(text, r"\lambda=(2,2,1)", r"\mu=(1,1,2,1)", "(3,3,2)/(2)", "(2,3,1)", "(3,2,1)")
    section = source.split('id="ssytSwapContent"', 1)[1].split('id="ssytSwapMatrices"', 1)[0]
    grids = Page(section, "ytableau").tables
    if len(grids) != 6:
        raise ValueError("expected three pairs of tableaux")
    cases = []
    for i, (name, outer, inner, weight) in enumerate([
        ("straightSwap", [2, 2, 1], [], [1, 1, 2, 1]),
        ("skewSwap", [3, 3, 2], [2], [2, 3, 1]),
        ("sortedSwap", [3, 3, 2], [2], [3, 2, 1]),
    ]):
        pair = []
        for grid in grids[2*i:2*i+2]:
            rows = []
            if sorted(grid) != [1, 2, 3]:
                raise ValueError("unexpected rows in the swap example")
            for j, width in enumerate(outer):
                start = inner[j] if j < len(inner) else 0
                row = grid[j+1]
                if sorted(row) != list(range(start+1, width+1)):
                    raise ValueError("unexpected skew shape in the swap example")
                rows.append([int(row[c]) for c in sorted(row)])
            pair.append(rows)
        cases.append({"id": name, "input": [outer, inner, weight],
                      "values": {"tableaux": sorted(pair)}})
    return cases


def stretched_kostka(source):
    text = Page(source).after("hstarFlaggedKostkaExample", "hstarFlaggedKostkaLean")
    require(text, r"\lambda=(2,2,2)", r"\mu=\emptyset", r"\nu=(1,1,1,1,1,1)",
            r"f(k)=\binom{k+4}{4}+\binom{k+2}{4}", "d=4")
    counts, = match(r"f\(0\),\\dotsc,f\(4\)=([\d,]+)\.\\\)", text)
    h, = match(r"h\^\*\(t\)=([\dt+^]+)\.\\\)", text)
    section = source.split('id="hstarFlaggedKostkaExample"', 1)[1].split('id="hstarFlaggedKostkaLean"', 1)[0]
    pairs = re.findall(r"\((\d{3}),(\d{3})\)", text)
    ones = [[[int(a), int(b)] for a, b in zip(left, right)] for left, right in pairs]
    exceptions = [numeric_rows(grid) for grid in Page(section, "ytableau").tables]
    return {"id": "hstar", "input": [[2, 2, 2], [1]*6],
            "values": {"counts": list(map(int, counts.split(","))), "h": polynomial(h),
                       "ones": ones, "exceptions": exceptions}}


def sieving(source):
    text = Page(source).after("cspStretchedProofFour", "cspStretchedProofRows")
    require(text, r"\lambda=(1,1)", r"\mu=\varnothing", "n=4", r"\pmod{q^4-1}")
    counts = [int(match(fr"a_{d}=(\d+)\.", text)[0]) for d in (1, 2, 4)]
    row, = match(r"F_\{\(4,4\)\}\(q\)&\\equiv([\dq+^]+)\\\\", text)
    return {"id": "sieving", "input": [[1, 1], 4],
            "values": {"cycles": counts, "residues": polynomial(row, "q")}}


def extract(tableaux, problems, partitions, csp, kostka, swap_page, numerator_page, stretched):
    page = Page(tableaux)
    straight = page.after("sytDescentRealRooted", "skewAlphabetZeros")
    cases = [recurrence(kostka)]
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
    cases.extend(swaps(swap_page))
    cases.append(stretched_kostka(numerator_page))
    cases.append(sieving(stretched))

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

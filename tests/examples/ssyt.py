"""Distinguish alphabet size from stretching in the tableau examples."""

import re
from .rendered import Page, match, polynomial

CRATES = {"sym-poly-multipoly": "sym-poly/multipoly"}


def require(text, *tokens):
    for token in tokens:
        if token not in text:
            raise ValueError(f"missing tableau term {token!r}")


def extract(tableaux, problems):
    page = Page(tableaux)
    straight = page.after("sytDescentRealRooted", "skewAlphabetZeros")
    cases = []
    for shape in ("22", "32"):
        name = "W_{(" + ",".join(shape) + ")}"
        row = match(re.escape(name) + r"=([0-9+t^]+)", straight)[0]
        cases.append({"id": shape, "input": [list(map(int, shape)), []],
                      "values": {"W": polynomial(row)}})
    require(straight, r"W_{(2,2)}(t)=t+t^2.", r"-1\lt-2/3\lt0=0")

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

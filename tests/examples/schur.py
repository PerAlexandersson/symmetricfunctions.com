"""Read the paired shapes, tableaux and basis coefficients from the rendered pages."""


import re

from .rendered import Page, match

CRATES = {"sym-poly-core": "sym-poly/core", "sym-poly-sym": "sym-poly/sym"}


def indices(text, function, shape):
    body = match(r"\\schurS_\{" + shape + r"\}=\\begin\{vmatrix\}(.*?)\\end\{vmatrix\}", text)[0]

    def index(entry):
        if entry in ("0", "1"):
            return int(entry) - 1
        return int(match(r"^\\" + function + r"_(\d+)$", entry)[0])

    return [[index(entry) for entry in row.split("&")] for row in body.split(r"\\")]


def degree_four(page):
    text = page.after("standardTransitionFour", "inverseKostkaCancellation")
    blocks = re.findall(r"\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}", text)
    if len(blocks) != 6:
        raise ValueError("expected two matrix equations")
    parts = [[4], [3, 1], [2, 2], [2, 1, 1], [1, 1, 1, 1]]
    values = {}
    for offset, key, symbol in [(0, "h", "completeH"), (3, "e", "elementaryE")]:
        for i, basis in [(offset, "schurS"), (offset + 2, symbol)]:
            expected = "".join("\\" + basis + "_{" + "".join(map(str, p)) + r"}\\" for p in parts)
            if blocks[i] != expected:
                raise ValueError(f"wrong order of {basis} indices")
        values[key] = [[int(c) for c in row.split("&")]
                       for row in blocks[offset + 1].removesuffix(r"\\").split(r"\\")]
    return {"id": "degree4", "input": parts, "values": values}


def specializations(page):
    text = page.after("standardSpecialization441", "jacobiStirlingSpecializations")
    shape = list(map(int, match(r"\\lambda=\(([\d,]+)\)", text)[0].split(",")))
    size = int(match(r"\\\(k=(\d+)\.", text)[0])
    index = "".join(map(str, shape))
    values = []
    for name in ("monomial", "forgotten", "powerSum", "completeH", "elementaryE"):
        start = re.escape("\\" + name + "_{" + index + "}(1^" + str(size) + ")")
        values.append(int(match(start + r"&?=(?:[^.,=]+=)?(-?\d+)[.,]", text)[0]))
    return {"id": "repeated", "input": [shape, size], "values": {"specializations": values}}


def coefficients(text, symbol):
    """Read an entire signed expansion with single-digit partition parts."""
    values = {}
    term = re.compile(r"([+-]?)(\d*)\\" + symbol + r"_\{([1-9]+)\}")
    pos = 0
    while pos < len(text):
        hit = term.match(text, pos)
        if not hit or (pos and not hit[1]) or hit[3] in values:
            raise ValueError(f"invalid or repeated {symbol} term at {text[pos:]}")
        values[hit[3]] = int(hit[2] or 1) * (-1 if hit[1] == "-" else 1)
        pos = hit.end()
    return [[list(map(int, key)), values[key]] for key in sorted(values)]


def petrie_cases(page):
    straight = page.after("petrieInSchur", "petrieNabla")
    sums = re.findall(r"\\\[G\(4,8\)=(.*?)\.\\\]", straight)
    if len(sums) != 2:
        raise ValueError("expected both expansions of G(4,8)")
    product = page.after("petriePowerSumExample", "petrieHopf")
    terms, target, n, value = match(
        r"G\(3,4\)=(.*?),\\qquad\[\\schurS_\{([1-9]+)\}\]\\,"
        r"G\(3,4\)\\powerSum_(\d+)=(-?\d+)\.", product)
    modular = page.after("petrieModularBoundary", "modularSchurCharacters")
    match(r"\\lambda=\(3,2,1\).*?k=5\..*?G\(5,\\lambda\)&=\\det\\begin\{pmatrix\}"
          r"\\completeH_3&\\completeH_4&\\completeH_5-\\powerSum_5\\\\"
          r"\\completeH_1&\\completeH_2&\\completeH_3\\\\0&1&\\completeH_1"
          r"\\end\{pmatrix\}\\\\&=\\schurS_\{321\}-\\powerSum_5\\completeH_1\.", modular)
    negative = int(match(r"\\monomial_6\\\)and\\\(\\monomial_\{51\}\\\)"
                         r"havecoefficient\\\((-?\d+)\.", modular)[0])
    expansion = match(r"G\(4,\(4,4\)\)&=G\(4,4\)\^2-G\(4,5\)G\(4,3\)\\\\&="
                      r"(.*?)\.\\end\{aligned\}", modular)[0]
    return [
        {"id": "petrie8", "input": [4, 8],
         "values": {"monomial": coefficients(sums[0], "monomial"),
                    "schur": coefficients(sums[1], "schurS")}},
        {"id": "power3", "input": [3, 4, int(n), list(map(int, target))],
         "values": {"schur": coefficients(terms, "schurS"), "product": int(value)}},
        {"id": "boundary", "input": [5, [3, 2, 1]], "values": {"monomial": [[[5, 1], negative], [[6], negative]]}},
        {"id": "modular", "input": [4, [4, 4]],
         "values": {"schur": coefficients(expansion.replace(r"\\&\quad", ""), "schurS")}},
    ]


def extract(source, standard, petrie):
    page = Page(source)
    intro = page.after("schur421", "schur421Determinants")
    formulas = page.after("schur421Determinants", "schurSpecializations")
    bases = Page(standard)
    example = bases.after("standardBases421", "powerSum")
    shape = match(r"\\lambda=\(([\d,]+)\)", intro)[0].split(",")
    dual = match(r"\\lambda'=\(([\d,]+)\)", intro)[0].split(",")
    key = "".join(shape)
    conjugate = "".join(dual)
    weight = match(r"x_1\^(\d)x_2\^(\d)x_3\^(\d)", intro)
    mu = "".join(weight)
    kostka = [int(match("K_\\{" + index + "," + mu + r"\}=(\d+)", intro)[0])
              for index in (key, conjugate)]
    hall = []
    for basis, index in [("completeH", key), ("elementaryE", conjugate), ("elementaryE", key)]:
        pattern = (r"\\langle\\" + basis + r"_\{" + mu + r"\},\\schurS_\{" +
                   index + r"\}\\rangle=(\d+)")
        hall.append(int(match(pattern, example)[0]))

    block = source.split('id="schur421"', 1)[1].split('id="schur421Determinants"', 1)[0]
    grids = Page(block, "ytableau").tables
    if len(grids) != 4:
        raise ValueError("expected two diagrams and two fillings at #schur421")
    for grid, parts in zip(grids[:2], (shape, dual)):
        if [len(row) for row in grid.values()] != list(map(int, parts)):
            raise ValueError(f"diagram does not have shape {parts}")
    tableaux = sorted([[int(value) for _, value in sorted(row.items())]
                       for _, row in sorted(grid.items())] for grid in grids[2:])
    matrix = indices(formulas, "completeH", key)
    if matrix != indices(formulas, "elementaryE", conjugate):
        raise ValueError("the two Jacobi–Trudi determinants use different indices")
    denominators = match(r"\\completeH_\{44\}=15\^2=(\d+)\\\)and"
                         r"\\\(\\completeH_\{521\}=21\\cdot6\\cdot3=(\d+)", example)
    return [{"id": key, "input": [list(map(int, shape)), list(map(int, weight))],
             "values": {"conjugate": list(map(int, dual)), "tableaux": tableaux,
                        "kostka": kostka, "hall": hall, "indices": matrix}},
            {"id": "normalization", "input": [[4, 4], [5, 2, 1], 3],
             "values": {"denominators": list(map(int, denominators))}},
            specializations(bases), degree_four(bases), *petrie_cases(Page(petrie, None))]

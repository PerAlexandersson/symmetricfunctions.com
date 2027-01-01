"""Read the paired shapes, tableaux and basis coefficients from two pages."""


from .rendered import Page, match

CRATES = {"sym-poly-core": "sym-poly/core", "sym-poly-sym": "sym-poly/sym"}


def indices(text, function, shape):
    body = match(r"\\schurS_\{" + shape + r"\}=\\begin\{vmatrix\}(.*?)\\end\{vmatrix\}", text)[0]

    def index(entry):
        if entry in ("0", "1"):
            return int(entry) - 1
        return int(match(r"^\\" + function + r"_(\d+)$", entry)[0])

    return [[index(entry) for entry in row.split("&")] for row in body.split(r"\\")]


def extract(source, standard):
    page = Page(source)
    intro = page.after("schur421", "schur421Determinants")
    formulas = page.after("schur421Determinants", "schurSpecializations")
    example = Page(standard).after("standardBases421", "powerSum")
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
    return [{"id": key, "input": [list(map(int, shape)), list(map(int, weight))],
             "values": {"conjugate": list(map(int, dual)), "tableaux": tableaux,
                        "kostka": kostka, "hall": hall, "indices": matrix}}]

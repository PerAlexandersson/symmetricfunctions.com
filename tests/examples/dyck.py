"""Read the five rendered Dyck tables and the examples for area sequence 01223."""

import re
from .rendered import Page, match

CRATES = {"combpoly": "combpoly", "combinatoric-core": "combinatoric-core"}


def coefficients(formula):
    """Nonnegative integer coefficients in increasing order, including zeros."""
    terms = {}
    for term in formula.split("+"):
        if term.isdecimal():
            power, number = 0, int(term)
        else:
            monomial = re.fullmatch(r"(\d*)t(?:\^(?:\{(\d+)\}|(\d+)))?", term)
            if not monomial:
                raise ValueError(f"invalid term {term!r} in {formula!r}")
            number = int(monomial[1] or "1")
            power = int(monomial[2] or monomial[3] or "1")
        if power in terms or power > 5:
            raise ValueError(f"unexpected power {power} in {formula!r}")
        terms[power] = number
    return [terms.get(i, 0) for i in range(max(terms) + 1)]


def numbers(text):
    return [int(x) for x in text.split(",")]


def shape(text):
    outer, inner = match(r"^\(([\d,]+)\)(?:/\(([\d,]+)\))?$", text)
    rows = numbers(outer)
    return [rows, numbers(inner) if inner else [0] * len(rows)]


def intervals(text):
    pairs = []
    for entry in text.split("],["):
        points = numbers(entry.strip("[]"))
        if len(points) not in (1, 2):
            raise ValueError(f"invalid clique {entry}")
        pairs.append([points[0], points[-1]])
    return pairs


HEADERS = [
    [r"a", r"\lambda_D", r"\pi_D", r"A_1,\dotsc,A_r", "F_D"],
    ["a", "Q_D", "P_D"],
    ["a", "S_D", "w_D"],
    ["a", "F_D", "N_D", "R_D"],
    ["a", "F_D", "Z_D"],
]


def read_tables(tables):
    if len(tables) != len(HEADERS):
        raise ValueError(f"expected five Dyck tables, found {len(tables)}")
    cases = {}
    for header, grid in zip(HEADERS, tables):
        rows = [[row[i] for i in range(1, len(row) + 1)] for _, row in sorted(grid.items())]
        if len(rows) != 15 or rows[0] != header:
            raise ValueError(f"expected a header {header} and fourteen data rows")
        seen = set()
        for row in rows[1:]:
            key = row[0]
            if key in seen or not re.fullmatch(r"\d{4}", key) or len(row) != len(header):
                raise ValueError(f"duplicate or malformed row {key} under {header}")
            seen.add(key)
            values = cases.setdefault(key, {})
            for field, cell in zip(header[1:], row[1:]):
                if field == r"\lambda_D":
                    name, value = "board", list(map(int, cell))
                elif field == r"\pi_D":
                    name, value = "permutation", list(map(int, cell))
                elif field.startswith("A_"):
                    name, value = "cliques", intervals(cell)
                elif field == "F_D":
                    name, value = "shape", shape(cell)
                else:
                    name, value = field[0], coefficients(cell)
                if values.setdefault(name, value) != value:
                    raise ValueError(f"{key} has inconsistent {name} in table {header}")
        if seen != set(cases):
            raise ValueError(f"area sequences differ in table {header}")
    return [{"id": key, "input": list(map(int, key)), "values": values}
            for key, values in sorted(cases.items())]


def running_example(page):
    objects = page.after("dyckPathRunningExample", "dyckPathSemilengthFour")
    bruhat = page.after("dyckPathBruhatPolynomials", "dyckPathGraphPolynomials")
    graph = page.after("dyckPathGraphPolynomials", "dyckPathSkewPolynomials")
    skew = page.after("dyckPathSkewPolynomials", "dyckPathParticles")
    z = page.after("dyckPathZFive").split("semilengthfour", 1)[0]
    key = match(r"areasequence\\\((\d+)\\\)", z)[0]
    data = numbers(match(r"a=\(([\d,]+)\)", objects)[0])
    pairs = re.findall(r"A_(\d+)=\[([\d,]+)\]", objects)
    if [label for label, _ in pairs] != ["1", "2"]:
        raise ValueError(f"{key} has unexpected clique indices")
    sets = [numbers(s) for s in re.findall(r"\\\{([\d,]+)\\\}", z)]
    values = {
        "board": numbers(match(r"\\lambda_D=\(([\d,]+)\)", objects)[0]),
        "permutation": list(map(int, match(r"\\pi_D=(\d+)", objects)[0])),
        "cliques": [numbers(pair) for _, pair in pairs],
        "shape": shape(match(r"F_D=(\([\d,]+\))", objects)[0]),
        "dependent": sets[:1],
        "flats": sets[1:],
    }
    for field, text in (("Q", bruhat), ("P", bruhat), ("S", graph), ("w", graph),
                        ("N", skew), ("R", skew), ("Z", z)):
        lhs = field + ("_D" if field in ("N", "R") else r"_D\(t\)")
        pattern = lhs + r"&?=([0-9t^{}+]+)(?=[.,\\])"
        values[field] = coefficients(match(pattern, text)[0])
    if coefficients(match(r"R_D\(t\)=([^\\]+)\\\)", z)[0]) != values["R"]:
        raise ValueError(f"{key} has different R polynomials in the skew and Z examples")
    return {"id": key, "input": data, "values": values}


def extract(source):
    page = Page(source)
    page.after("dyckPathSemilengthFour")
    return read_tables(page.tables) + [running_example(page)]

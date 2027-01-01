"""Printed big descents, long cycles, matchings and acyclic sinks."""

from .rendered import Page, match, polynomial

CRATES = {"combpoly": "combpoly", "combinatoric-core": "combinatoric-core"}


def extract(words, graphs):
    cases = []

    def add(tag, n, coeffs):
        cases.append({"id": tag, "input": [n], "values": {"coefficients": coeffs}})

    def table(anchor, header, names):
        source = words.split(f'id="{anchor}"', 1)[-1]
        grid = Page(source, "array").tables[0]
        title, *rows = [list(row.values()) for _, row in sorted(grid.items())]
        if title != ["n", *header]:
            raise ValueError(f"unexpected columns at {anchor}")
        for index, *values in rows:
            for tag, tex in zip(names, values, strict=True):
                add(f"{tag}-{index}", int(index), polynomial(tex))

    page = Page(words)
    big = page.after("conjBigDescents")
    pair, = match(r"B_7\(t;123,132\)=([0-9+t^]+)", big)
    add("pair-7", 7, polynomial(pair))
    table("conjBigDescents", ["B_n(t;132)", "B_n(t;321)"], ["b132", "b321"])
    for tag, letter, anchor, stat in [
        ("exc", "E", "longCycleExcedances", "exc"),
        ("des", "D", "longCycleDescentsRealRooted", "des"),
    ]:
        section = page.after(anchor)
        for token in [rf"{letter}_{{0,k}}=1", rf"{letter}_{{n,k}}=0\)for\(0\lt{{}}n\lt{{}}k",
                      rf"{letter}_{{n,k}}(t)\coloneqq\sum_{{\pi\in\symS_n^{{(k)}}}}t^{{\{stat}(\pi)}}"]:
            if token not in section:
                raise ValueError(f"missing long-cycle convention {token}")
        for n in range(3):
            add(f"{tag}-{n}", n, [int(n == 0)])
        table(anchor, [letter + "_{n,3}(t)"], [tag])

    page = Page(graphs)
    path, = match(r"F_6\(x\)=([0-9+x^]+)", page.after("matchingPolynomial"))
    add("path", 6, polynomial(path, "x"))
    touchard = page.after("touchardAsMatching")
    stairs, = match(r"\\mu_\{G_4\}\(x\)=([0-9+x^]+)", touchard)
    coeffs = polynomial(stairs, "x")
    if any(f"S(4,{4-j})={coeffs[j]}" not in touchard for j in (1, 2)):
        raise ValueError("the two matching counts disagree with the polynomial")
    add("staircase", 4, coeffs)
    ladder = page.after("ladderSinkPolynomials")
    for n in range(1, 5):
        row, = match(rf"S_{n}(?:\(t\))?&?=([0-9+t^]+)", ladder)
        add(f"ladder-{n}", n, polynomial(row))
    return cases

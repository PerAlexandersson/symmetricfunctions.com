"""Check the operator order and the displayed ordinary and dual biword pairs."""

from .rendered import Page, match

CRATES = {"sym-poly-core": "sym-poly/core", "combinatoric-core": "combinatoric-core"}


def images(cycle):
    entries = [int(x) for x in cycle.split(",")]
    if len(set(entries)) != len(entries) or not set(entries) <= {2, 3, 4}:
        raise ValueError(f"invalid cycle on second-row entries {entries}")
    action = dict(zip(entries, entries[1:] + entries[:1]))
    return [action.get(i, i) for i in [2, 3, 4]]


def extract(source, rsk):
    page = Page(source)
    order = page.after("evacuationOrderExample", "RSKvsDualRSK")
    if r"\promotion^n&=\evac^*\circ\evac." not in page.after("evacuation", "evacuationOrderExample"):
        raise ValueError("unexpected order of the two evacuations")
    shape = match(r"ofshape\\\(\(([\d,]+)\)", order)[0]
    cycle = r"\\\(\(([\d,]+)\)"
    values = {}
    for key, prefix in [("promotion", "bythecycle"), ("evacuation", r"(?<!dual)evacuationby"),
                        ("dual", "anddualevacuationby")]:
        values[key] = images(match(prefix + cycle, order)[0])
    start, four = match(r"Startingwith\\\((\d+),\\\)fourpromotionsgive\\\((\d+)", order)
    values["four"] = int(four)
    values["opposite"] = int(match(r"oppositeordergives\\\((\d+)", order)[0])
    action = {"id": "31", "input": [list(map(int, shape.split(","))), int(start)], "values": values}

    example = page.after("dualBiwordEvacuationExample", "tableauOpRelations")
    m, u, v = [match(k + r"=(\d+)", example)[0] for k in "muv"]
    x, y = match(r"Thenewrowsare\\\((\d+)\\\)and\\\((\d+)", example)
    block = source.split('id="dualBiwordEvacuationExample"', 1)[1].split('id="tableauOpRelations"', 1)[0]
    grids = Page(block, "ytableau").tables
    tables = [[[int(cell) for _, cell in sorted(row.items())] for _, row in sorted(grid.items())]
              for grid in grids]
    biword = {"id": "biword", "input": [int(m), list(map(int, u)), list(map(int, v))],
              "values": {"ordinary": tables[:2], "dual": tables[2:],
                         "transformed": [list(map(int, x)), list(map(int, y))]}}
    symmetries = Page(rsk).after("rskDual", "rskBurge")
    for arrow in ("rskArrow", "rskDualArrow"):
        identity = r"\revCompl(\pi)" + "\\" + arrow + r"(\evac(P),\evac(Q))"
        if symmetries.count(identity) != 1:
            raise ValueError(f"rsk.htm#rskDual unexpected reverse-complement for {arrow}")
    return [action, biword]

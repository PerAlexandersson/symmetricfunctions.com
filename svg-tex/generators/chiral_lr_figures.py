#!/usr/bin/env python3
"""Generate and verify the oriented four-label LR puzzle illustrations.

Run from any directory:
    python3 svg-tex/generators/chiral_lr_figures.py

The six survey figures are the unique row-by-row lifts of lrSurveyKT1..6,
in exactly that order. The other figures use the explicit families in the
proof page. All triples here are in fixed lattice-direction order (L,R,H).
Only Python's standard library is needed. The output is TikZ source; run
the site's SVG build to obtain the corresponding image assets.
"""

from collections import Counter
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "svg-tex" / "src"
KT = {"000", "111", "0x1", "10x", "x10"}
PHI = {
    "up": {
        "000": "000", "01b": "111", "0a1": "0x1", "10a": "10x",
        "111": "111", "a00": "000", "aab": "0x1", "ab1": "0x1",
        "b10": "x10",
    },
    "down": {
        "000": "000", "b10": "x10", "011": "111", "111": "111",
        "aa1": "0x1", "10a": "10x", "abb": "0x1",
    },
}
PREIMAGES = {
    direction: {kt: tuple(ch for ch, image in mapping.items() if image == kt)
                for kt in KT}
    for direction, mapping in PHI.items()
}


def cells(n):
    for row in range(n):
        for col in range(row + 1):
            yield ("up", row, col)
            if col < row:
                yield ("down", row, col)


def cell_edges(cell):
    direction, row, col = cell
    if direction == "up":
        return (("L", row, col), ("R", row, col), ("H", row + 1, col))
    return (("L", row, col + 1), ("R", row, col), ("H", row, col))


def boundary(n, edges):
    return (
        "".join(edges["L", row, 0] for row in reversed(range(n))),
        "".join(edges["R", row, row] for row in range(n)),
        "".join(edges["H", n, col] for col in range(n)),
    )


def edge_labels(n, triangles, chiral=False):
    assert set(triangles) == set(cells(n))
    edges = {}
    for cell, triangle in triangles.items():
        assert triangle in (PHI[cell[0]] if chiral else KT), (cell, triangle)
        for edge, label in zip(cell_edges(cell), triangle):
            assert edges.setdefault(edge, label) == label, (edge, label)
    assert len(edges) == 3 * n * (n + 1) // 2
    return edges


def read_kt(path):
    source = path.read_text()
    n = int(re.search(r"\\LRBeginTriangle\{(\d+)\}", source)[1])
    edges = {}
    for direction, row, col, label, _ in re.findall(
        r"\\LREdge\{([LRH])\}\{(\d+)\}\{(\d+)\}\{([^}]+)\}\{([01])\}", source
    ):
        edge = direction, int(row), int(col)
        assert edge not in edges
        edges[edge] = "x" if label == "10" else label
    triangles = {cell: "".join(edges[e] for e in cell_edges(cell)) for cell in cells(n)}
    assert edge_labels(n, triangles) == edges
    printed = dict(re.findall(r"\\LRBoundaryWord\{([^}]+)\}\{([^}]+)\}", source))
    assert boundary(n, edges) == tuple(printed[side] for side in ("NW", "NE", "S"))
    return n, triangles


def admissible(kt_word, chiral_word):
    pos = 0
    while pos < len(kt_word):
        label = kt_word[pos]
        if label != "1":
            if chiral_word[pos] != {"0": "0", "x": "a"}[label]:
                return False
            pos += 1
            continue
        end = pos + 1
        while end < len(kt_word) and kt_word[end] == "1":
            end += 1
        run = chiral_word[pos:end]
        if run not in ("1" * (end - pos), "1" + "b" * (end - pos - 1)):
            return False
        pos = end
    return True


def lift(n, kt_triangles):
    """Use all triangle preimages, retaining only edge matching and the ends.

    No admissibility filter is applied. Uniqueness and the horizontal-run
    property are checked after each complete row has been reconstructed.
    """
    kt_edges = edge_labels(n, kt_triangles)
    lower = "".join(kt_edges["H", n, col] for col in range(n))
    result = {}
    for row in reversed(range(n)):
        partial = [(kt_edges["L", row, 0], "", [])]
        for col in range(row + 1):
            next_partial = []
            for left, upper, chosen in partial:
                for up in PREIMAGES["up"][kt_triangles["up", row, col]]:
                    if up[0] != left or up[2] != lower[col]:
                        continue
                    if col == row:
                        if up[1] == kt_edges["R", row, row]:
                            next_partial.append((up[1], upper, chosen + [up]))
                    else:
                        for down in PREIMAGES["down"][kt_triangles["down", row, col]]:
                            if down[1] == up[1]:
                                next_partial.append((down[0], upper + down[2], chosen + [up, down]))
            partial = next_partial
        assert len(partial) == 1, (row, len(partial))
        _, upper, chosen = partial[0]
        for col in range(row + 1):
            result["up", row, col] = chosen[2 * col]
            if col < row:
                result["down", row, col] = chosen[2 * col + 1]
        assert admissible("".join(kt_edges["H", row, col] for col in range(row)), upper)
        lower = upper
    chiral_edges = edge_labels(n, result, chiral=True)
    assert boundary(n, chiral_edges) == boundary(n, kt_edges)
    assert {cell: PHI[cell[0]][tile] for cell, tile in result.items()} == kt_triangles
    return result


def unit_family(n):
    assert n >= 2
    return {cell: ("111" if cell[1] < 2 else "0x1" if cell[2] < 2 else "000")
            for cell in cells(n)}


def pieri_family(n):
    assert n >= 4
    result = unit_family(n)
    for cell in cells(n):
        direction, row, col = cell
        if row == n - 1:
            result[cell] = "111" if col < (3 if direction == "up" else 2) else "x10"
    return result


def verify_families():
    for n in (4, 5, 6, 8):
        a, b = unit_family(n), pieri_family(n)
        ea, eb = edge_labels(n, a), edge_labels(n, b)
        assert boundary(n, ea) == ("0" * (n - 2) + "11", "11" + "0" * (n - 2), "11" + "0" * (n - 2))
        assert boundary(n, eb) == ("1" + "0" * (n - 3) + "11", "11" + "0" * (n - 3) + "1", "111" + "0" * (n - 3))
        assert all(a[cell] == b[cell] for cell in cells(n) if cell[1] < n - 1)
        ca = edge_labels(n, lift(n, a), chiral=True)
        cb = edge_labels(n, lift(n, b), chiral=True)
        assert all(ca["H", row, 1] != cb["H", row, 1] for row in range(2, n))
        assert sum(label == "b" and edge[0] == "H" for edge, label in ca.items()) == (n - 1) // 2


PREAMBLE = r"""\documentclass[border=2mm]{standalone}
\usepackage{tikz}
\input{lr-planar-models}
\tikzset{
  lr chiral/.style={lr labels=true,lr tiles=false,
    lr edge/.style={line width=0.4pt},
    lr boundary/.style={line width=1.2pt},
    lr edge a/.style={densely dashed},
    lr edge b/.style={line width=0.85pt},
    lr edge x/.style={densely dashed,draw=black!60},
    lr label/.style={font=\footnotesize,fill=white,inner sep=0.65pt},
    lr label b/.style={font=\footnotesize\bfseries}},
  lr tile bottom/.style={fill=black!9},
}
% Generated by svg-tex/generators/chiral_lr_figures.py.
% All triples use fixed lattice directions (L,R,H).
"""


def puzzle_commands(n, triangles, *, highlight=False, shade_bottom=False, labels=True):
    chiral = any(tile not in KT for tile in triangles.values())
    edges = edge_labels(n, triangles, chiral=chiral)
    out = [rf"\LRBeginTriangle{{{n}}}"]
    for direction, row, col in cells(n):
        tile = triangles[direction, row, col]
        kind = "bottom" if shade_bottom and row == n - 1 else "plain"
        out.append(rf"\LRTile{{{direction}}}{{{row}}}{{{col}}}{{{kind}}}{{{','.join(tile)}}}")
    for edge, label in sorted(edges.items()):
        direction, row, col = edge
        exterior = int((direction == "H" and row == n) or
                       (direction == "L" and col == 0) or
                       (direction == "R" and col == row))
        out.append(rf"\LREdge{{{direction}}}{{{row}}}{{{col}}}{{{label}}}{{{exterior}}}")
    if labels:
        for (direction, row, col), label in sorted(edges.items()):
            out.append(rf"\LRLabel{{{direction}}}{{{row}}}{{{col}}}{{{label}}}{{\mathtt{{{label}}}}}")
    if highlight:
        out.extend([r"\LREdgeEnds{H}{2}{1}", r"\draw[line width=0.8pt] \LRm circle[radius=0.17];"])
    for side, word in zip(("NW", "NE", "S"), boundary(n, edges)):
        out.append(rf"\LRBoundaryWord{{{side}}}{{{word}}}")
    out.append(r"\LREndTriangle")
    return "\n".join(out)


def write_survey(index, n, triangles):
    source = PREAMBLE + rf"""
% Unique lift of lrSurveyKT{index}.tex; the survey gallery order is unchanged.
\begin{{document}}
\begin{{tikzpicture}}[lr puzzle,lr chiral,x=0.9cm,y=0.9cm]
\useasboundingbox (-5.35,-9.02) rectangle (5.35,0.35);
"""
    source += puzzle_commands(n, triangles) + "\n\\end{tikzpicture}\n\\end{document}\n"
    (SRC / f"lrSurveyChiral{index}.tex").write_text(source)


def write_locality(name, kt_triangles):
    n = 6
    chiral = lift(n, kt_triangles)
    source = PREAMBLE + r"""
\begin{document}
\begin{tikzpicture}[lr puzzle,lr chiral,x=0.88cm,y=0.88cm]
\useasboundingbox (-3.35,-5.58) rectangle (11.35,0.85);
\node[font=\small] at (0,0.6) {Knutson--Tao};
\node[font=\small] at (8,0.6) {Four-label rule};
\node[font=\Large] at (4,-2.6) {$\longmapsto$};
\begin{scope}[lr tiles=true]
"""
    source += puzzle_commands(n, kt_triangles, highlight=True, shade_bottom=True)
    source += "\n\\end{scope}\n\\begin{scope}[shift={(8,0)},lr tiles=true]\n"
    source += puzzle_commands(n, chiral, highlight=True, shade_bottom=True)
    source += "\n\\end{scope}\n\\end{tikzpicture}\n\\end{document}\n"
    (SRC / f"lrChiralLocality{name}.tex").write_text(source)


def write_pieces():
    source = PREAMBLE + r"""
\begin{document}
\begin{tikzpicture}[lr puzzle,lr chiral,x=1cm,y=1cm]
\node[font=\small] at (-3.2,0.65) {Upward triangles};
\node[font=\small] at (3.2,0.65) {Downward triangles};
"""
    for orientation in ("up", "down"):
        tiles = tuple(PHI[orientation])
        for index, tile in enumerate(tiles):
            x = (-4.8 if orientation == "up" else 1.6) + 1.6 * (index % 3)
            y = -1.5 * (index // 3)
            if orientation == "down":
                y += 0.8660254
            row = 0 if orientation == "up" else 1
            source += rf"\begin{{scope}}[shift={{({x},{y})}}]" + "\n"
            for (direction, erow, col), label in zip(cell_edges((orientation, row, 0)), tile):
                source += rf"\LREdge{{{direction}}}{{{erow}}}{{{col}}}{{{label}}}{{0}}" + "\n"
                source += rf"\LRLabel{{{direction}}}{{{erow}}}{{{col}}}{{{label}}}{{\mathtt{{{label}}}}}" + "\n"
            source += "\\end{scope}\n"
    source += "\\end{tikzpicture}\n\\end{document}\n"
    (SRC / "lrChiralPieces.tex").write_text(source)


def write_card():
    source = PREAMBLE.replace("border=2mm", "border=0mm") + r"""
\definecolor{iconblue}{RGB}{70,140,255}
\begin{document}
\begin{tikzpicture}[line cap=round,line join=round]
\useasboundingbox (-1,-1) rectangle (1,1);
\draw[line width=1.2mm,rounded corners=0.25cm] (-0.9,-0.9) rectangle (0.9,0.9);
\begin{scope}[shift={(0,0.63)},x=0.36cm,y=0.36cm,lr chiral,
  lr labels=false,lr edge/.style={line width=0.25mm},
  lr boundary/.style={line width=0.5mm},
  lr edge b/.style={draw=iconblue,line width=0.6mm}]
"""
    source += puzzle_commands(4, lift(4, unit_family(4)), labels=False)
    source += "\n\\end{scope}\n\\end{tikzpicture}\n\\end{document}\n"
    (SRC / "card-lrChiralPuzzlesProof.tex").write_text(source)


def main():
    verify_families()
    for index in range(1, 7):
        n, kt_triangles = read_kt(SRC / f"lrSurveyKT{index}.tex")
        chiral = lift(n, kt_triangles)
        write_survey(index, n, chiral)
        counts = Counter(chiral.values())
        print(f"survey {index}: {n*n} valid triangles; unique lift; unchanged boundary; "
              f"{len(counts)} triangle triples used")
    write_pieces()
    write_locality("A", unit_family(6))
    write_locality("B", pieri_family(6))
    write_card()
    print("Wrote ten TikZ sources; checked all shared edges, boundary words, and KT images.")


if __name__ == "__main__":
    main()

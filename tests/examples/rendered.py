"""Extract text, labeled sections and CSS grids from SymCat HTML."""

import re
from html.parser import HTMLParser


class Page(HTMLParser):
    """The renderer uses spans in a CSS grid for a TeX tabular."""

    def __init__(self, source, table_class="tabular"):
        super().__init__()
        self.table_class = table_class
        self.tables = []
        self.anchors = {}
        self.parts = []
        self.depth = 0
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.anchors[attrs["id"]] = len(self.parts)
        if tag != "span":
            return
        classes = attrs.get("class", "").split()
        if self.table_class in classes:
            self.tables.append({})
            self.depth = 1
        elif self.depth:
            self.depth += 1
            if self.depth == 2:
                self.cell = None
                if "rule" not in classes and "cell-none" not in classes:
                    row, col = match(r"grid-row:\s*(\d+);\s*grid-column:\s*(\d+)", attrs["style"])
                    self.cell = self.tables[-1].setdefault(int(row), {})
                    self.column = int(col)
                    self.start = len(self.parts)

    def handle_endtag(self, tag):
        if tag == "span" and self.depth:
            if self.depth == 2 and self.cell is not None:
                if self.column in self.cell:
                    raise ValueError("two cells in the same grid position")
                tex = "".join(self.parts[self.start:])
                self.cell[self.column] = match(r"^\$([^$]+)\$$", tex)[0] if tex else ""
            self.depth -= 1

    def handle_data(self, data):
        self.parts.append("".join(data.split()))

    def after(self, start, end=None):
        for anchor in (start, end):
            if anchor and anchor not in self.anchors:
                raise ValueError(f"missing #{anchor}")
        return "".join(self.parts[self.anchors[start]:self.anchors.get(end)])


def match(pattern, text):
    hits = re.findall(pattern, text)
    if len(hits) != 1:
        raise ValueError(f"expected one match for {pattern!r}, found {len(hits)}")
    return hits if isinstance(hits[0], str) else hits[0]

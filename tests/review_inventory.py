"""Export the family index and article review queues as UTF-8 TSV."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass, field
from html.parser import HTMLParser
import json
from pathlib import Path
import sys


RESULTS = ("theorem", "lemma", "proposition", "corollary")
QUESTIONS = ("conjecture", "problem", "question")
FAMILY_FIELDS = ("Name", "Symbol", "Space", "Basis", "Year", "Bib", "Category", "Keywords")


def families(temp):
    records = json.loads((temp / "site-polydata.json").read_text(encoding="utf-8"))
    labels = json.loads((temp / "site-labels.json").read_text(encoding="utf-8"))
    yield ("page", "family", "href", *FAMILY_FIELDS)
    for key, record in sorted(records.items(), key=lambda item: (item[1]["page"], item[0])):
        page = record["page"]
        href = labels[key]["href"]
        if href != f"{page}.htm#{key}":
            raise ValueError(f"{key} in {page} links to {href}")
        yield (page, key, href, *(record.get(k, "") for k in FAMILY_FIELDS))


@dataclass
class Entry:
    kind: str
    heading: str
    labels: list = field(default_factory=list)
    citations: list = field(default_factory=list)
    text: list = field(default_factory=list)

    def row(self, page, index):
        anchor = self.labels[0] if self.labels else self.heading
        href = f"{page}.htm" + (f"#{anchor}" if anchor else "")
        return (page, index, self.kind, href, ",".join(self.labels),
                ",".join(dict.fromkeys(self.citations)), " ".join("".join(self.text).split()))


class Article(HTMLParser):
    """Collect rendered blocks, including starred environments, in reading order."""

    def __init__(self, path):
        super().__init__()
        self.entries = []
        self.prose = []
        self.stack = []
        self.heading = ""
        self.started = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
        self.prose = [e for e in self.prose if "".join(e.text).strip()]
        if not self.started or self.stack:
            raise ValueError(f"{path}: missing or incomplete article")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ident = attrs.get("id", "")
        if tag == "section" and ident == "doc-section":
            self.started = True
            self.stack.append((tag, None))
            return
        if not self.stack:
            return

        classes = attrs.get("class", "").split()
        current = self.stack[-1][1]
        if tag in ("h2", "h3", "h4") and ident:
            self.heading = ident
        if tag in ("div", "details") and "env" in classes:
            kind, = (c for c in classes if c not in ("env", "collapsible"))
            current = Entry(kind, self.heading)
            self.entries.append(current)
        elif tag in ("p", "li") and current is None:
            current = Entry(tag, self.heading)
            self.prose.append(current)

        # A list item can contain paragraphs. An environment can contain
        # several paragraphs, lists, and other environments with their own labels.
        if tag in ("section", "div", "details", "li", "p"):
            self.stack.append((tag, current))
        if current:
            if "label" in classes and ident:
                current.labels.append(ident)
            if "cite" in classes and tag == "a":
                current.citations.append(attrs["href"].lstrip("#"))
            if tag in ("li", "p", "br"):
                current.text.append(" ")

    def handle_endtag(self, tag):
        if self.stack and tag == self.stack[-1][0]:
            self.stack.pop()

    def handle_data(self, data):
        if self.stack:
            current = self.stack[-1][1]
            if current:
                current.text.append(data)


def articles(mode, src, www):
    pages = sorted(src.glob("*.tex"))
    if not pages:
        raise ValueError(f"{src}: no TeX pages")
    if mode == "pages":
        yield ("page", *RESULTS, *QUESTIONS, "labelled", "prose")
    else:
        yield ("page", "position", "kind", "href", "labels", "citations", "text")
    for path in pages:
        page = path.stem
        article = Article(www / f"{page}.htm")
        if mode == "pages":
            counts = Counter(e.kind for e in article.entries)
            labelled = sum(bool(e.labels) for e in article.entries
                           if e.kind in RESULTS + QUESTIONS)
            yield (page, *(counts[k] for k in RESULTS + QUESTIONS), labelled, len(article.prose))
        else:
            entries = article.prose if mode == "prose" else article.entries
            for index, entry in enumerate(entries, 1):
                yield entry.row(page, index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("families", "pages", "blocks", "prose"))
    parser.add_argument("--temp", type=Path, default=Path("temp"))
    parser.add_argument("--www", type=Path, default=Path("www"))
    parser.add_argument("--src", type=Path, default=Path("tex-source"))
    args = parser.parse_args()
    if args.mode == "families":
        rows = families(args.temp)
    else:
        rows = articles(args.mode, args.src, args.www)
    csv.writer(sys.stdout, dialect="excel-tab", lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main()

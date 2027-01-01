"""Small independent HTML examples for the editorial exports."""

import json
from pathlib import Path
import tempfile
import unittest

from review_inventory import articles, families


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "page.tex").touch()
        self.html = self.root / "page.htm"
        self.html.write_text("""
            <p>Navigation</p><section id="doc-section">
            <h2 id="first">First</h2>
            <details class="env theorem collapsible"><summary>Result</summary>
            <p><span class="label" id="a"></span>One
            <a class="cite" href="#Book">ABC</a></p>
            <div class="env remark"><p><span class="label" id="b"></span>Nested</p></div>
            <p>Two <a class="cite" href="#Book">ABC</a></p></details>
            <h3 id="next">Next</h3>
            <div class="env conjecture"><p>Is it true?</p></div>
            <p><img src="diagram.svg"></p>
            <ul><li><p>A counterexample</p><p>More</p></li></ul>
            </section><section id="bibliography"><p>Book</p></section>
        """, encoding="utf-8")

    def rows(self, mode):
        data = articles(mode, self.root, self.root)
        header = next(data)
        return [dict(zip(header, row)) for row in data]

    def test_nested_blocks_and_fallback(self):
        theorem, remark, question = self.rows("blocks")
        self.assertEqual(theorem["href"], "page.htm#a")
        self.assertEqual(theorem["labels"], "a")
        self.assertEqual(theorem["citations"], "Book")
        self.assertEqual(theorem["text"], "Result One ABC Two ABC")
        self.assertEqual(remark["href"], "page.htm#b")
        self.assertEqual(question["href"], "page.htm#next")
        self.assertEqual(question["labels"], "")

    def test_prose_excludes_navigation_bibliography_and_environments(self):
        item, = self.rows("prose")
        self.assertEqual(item["text"], "A counterexample More")
        self.assertEqual(item["href"], "page.htm#next")

    def test_zero_counts_and_unbuilt_pages(self):
        (self.root / "index.tex").touch()
        with self.assertRaises(FileNotFoundError):
            self.rows("pages")
        (self.root / "index.htm").write_text('<section id="doc-section"></section>')
        index, page = self.rows("pages")
        self.assertEqual(index["labelled"], 0)
        self.assertEqual(page["theorem"], 1)
        self.assertEqual(page["conjecture"], 1)
        self.assertEqual(page["labelled"], 1)

    def test_article_required(self):
        self.html.write_text("<p>Nothing here</p>")
        with self.assertRaisesRegex(ValueError, "page.htm"):
            self.rows("blocks")

    def test_family_id_need_not_be_page_name(self):
        data = {"id": {"page": "page", "Basis": "?", "Year": "?"}}
        (self.root / "site-polydata.json").write_text(json.dumps(data))
        labels = self.root / "site-labels.json"
        labels.write_text(json.dumps({"id": {"href": "page.htm#id"}}))
        header, row = families(self.root)
        fields = dict(zip(header, row))
        self.assertEqual(fields["Basis"], "?")
        self.assertEqual(fields["Symbol"], "")
        labels.write_text(json.dumps({"id": {"href": "page.htm#page"}}))
        with self.assertRaisesRegex(ValueError, "page.htm#page"):
            list(families(self.root))


if __name__ == "__main__":
    unittest.main()

"""Mutation tests for the rendered examples and independent result streams."""

from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sys
import unittest

from check_examples import EXAMPLES, SUITES, compare, indexed, parse, run
from examples import (boundaries, chromatic, coefficients, deformations, dyck, nonsymmetric, posets,
                      rows, schur, ssyt, statistics, tableaux)


class PrintedExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = parse((EXAMPLES / "dyck.json").read_text())
        cls.page = (Path(os.environ["WWW_DIR"]) / cls.fixture["page"]).read_text()
        cls.rows = cls.fixture["cases"]

    def changed(self, before, after):
        self.assertIn(before, self.page)
        return dyck.extract(self.page.replace(before, after, 1))

    def compare_rows(self, actual):
        compare({"reviewed": self.rows, "printed": actual}, self.fixture)

    def test_coefficient(self):
        rows = self.changed("Z_D(t)=1+4t+t^2", "Z_D(t)=1+6t+t^2")
        with self.assertRaisesRegex(ValueError, r"dyckPathZFive.*01223.*Z\[1\]"):
            self.compare_rows(rows)

    def test_line_break(self):
        self.compare_rows(self.changed("Z_D(t)=1+4t+t^2", "Z_D(t)=1+\n 4t+t^2"))

    def test_lost_anchor(self):
        with self.assertRaisesRegex(ValueError, "missing #dyckPathZFive"):
            self.changed('id="dyckPathZFive"', 'id="lost"')

    def test_flats(self):
        with self.assertRaisesRegex(ValueError, "flats"):
            self.compare_rows(self.changed(r"\{1\},\{2\},\{3\}", r"\{1\},\{2\},\{5\}"))

    def test_duplicate_table_row(self):
        with self.assertRaisesRegex(ValueError, "duplicate or malformed"):
            self.changed("$0000$", "$0001$")

    def test_changed_case(self):
        for field, value in [("id", "99999"), ("input", [0, 1, 2, 3, 2])]:
            with self.subTest(field=field):
                rows = deepcopy(self.rows)
                rows[-1][field] = value
                with self.assertRaises(ValueError):
                    self.compare_rows(rows)

    def test_missing_case_or_coefficient(self):
        with self.assertRaisesRegex(ValueError, "missing case"):
            self.compare_rows(self.rows[:-1])
        rows = deepcopy(self.rows)
        del rows[-1]["values"]["R"]
        with self.assertRaisesRegex(ValueError, "R missing"):
            self.compare_rows(rows)

    def test_bad_output(self):
        for text in ("", "[{", '{"id":0,"id":1}'):
            with self.assertRaises(ValueError):
                parse(text)
        for rows in ([], self.rows * 2):
            with self.assertRaises(ValueError):
                indexed(rows)

    def test_unsuccessful_kernel(self):
        command = [sys.executable, "-c", "print('[1,2,3]'); raise SystemExit(4)"]
        with self.assertRaises(subprocess.CalledProcessError):
            run(command, EXAMPLES)

    def test_unmatched_engines(self):
        wrong = deepcopy(self.rows)
        wrong[-1]["values"]["Z"][1] = 3
        with self.assertRaises(ValueError) as caught:
            compare({"printed": self.rows, "Rust": self.rows, "Mathematica": wrong}, self.fixture)
        for pair in ("printed vs Mathematica", "Rust vs Mathematica"):
            self.assertIn(pair, str(caught.exception))


class SchurExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "schur.json").read_text())
        cls.page = (site / cls.fixture["page"]).read_text()
        cls.other = (site / cls.fixture["related"][0]).read_text()
        cls.petrie = (site / cls.fixture["related"][1]).read_text()

    def test_petrie_coefficients(self):
        for old, new, detail in [
                (r"+\monomial_{2111111}", "", "petrie8.*monomial"),
                (r"\powerSum_3=-2", r"\powerSum_3=2", "power3.*product"),
                (r"[\schurS_{2221}]", r"[\schurS_{322}]", "power3.*input"),
                (r"have coefficient \(-1.", r"have coefficient \(1.", "boundary.*values.monomial"),
                (r"2\schurS_{2222}", r"3\schurS_{2222}", "modular.*schur")]:
            with self.subTest(old=old):
                wrong = self.petrie.replace(old, new, 1)
                self.assertNotEqual(wrong, self.petrie)
                rows = schur.extract(self.page, self.other, wrong)
                with self.assertRaisesRegex(ValueError, detail):
                    compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_petrie_invalid_terms(self):
        for term in [r"+\schurS_{332}", r"-\schurS_{332}", r"+x", r"\schurS_{44}"]:
            with self.subTest(term=term), self.assertRaises(ValueError):
                schur.coefficients(r"\schurS_{332}" + term, "schurS")

    def test_conjugate_one_index(self):
        wrong = self.other.replace(r"\elementaryE_{322},\schurS_{3211}",
                                   r"\elementaryE_{322},\schurS_{421}", 1)
        self.assertNotEqual(wrong, self.other)
        with self.assertRaises(ValueError):
            schur.extract(self.page, wrong, self.petrie)

    def test_standard_specializations_and_transitions(self):
        for old, new, detail in [
                (r"\cdot3=378", r"\cdot3=377", "normalization.*denominators"),
                (r"\forgotten_{441}(1^4)=60", r"\forgotten_{441}(1^4)=120",
                 "repeated.*specializations"),
                ("1 &amp; -3 &amp; 1", "1 &amp; -2 &amp; 1", "degree4.*values.h")]:
            with self.subTest(old=old):
                wrong = self.other.replace(old, new, 1)
                self.assertNotEqual(wrong, self.other)
                rows = schur.extract(self.page, wrong, self.petrie)
                with self.assertRaisesRegex(ValueError, detail):
                    compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_wrong_tableau(self):
        prefix, section = self.page.split('id="schur421"', 1)
        wrong = section.replace("$1 $", "$2 $", 1)
        self.assertNotEqual(wrong, section)
        rows = schur.extract(prefix + 'id="schur421"' + wrong, self.other, self.petrie)
        with self.assertRaisesRegex(ValueError, "tableaux"):
            compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_wrong_determinant(self):
        prefix, section = self.page.split('id="schur421Determinants"', 1)
        wrong = section.replace(r"\elementaryE_6", r"\elementaryE_5", 1)
        self.assertNotEqual(wrong, section)
        with self.assertRaisesRegex(ValueError, "different indices"):
            schur.extract(prefix + 'id="schur421Determinants"' + wrong, self.other, self.petrie)


class TableauExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "tableaux.json").read_text())
        cls.page = (site / cls.fixture["page"]).read_text()
        cls.rsk = (site / cls.fixture["related"][0]).read_text()

    def test_changed_operator_or_biword(self):
        for old, new, field in [("(2,4,3)", "(2,3,4)", "promotion"),
                                ("u=11223", "u=11233", "input")]:
            with self.subTest(field=field):
                self.assertIn(old, self.page)
                rows = tableaux.extract(self.page.replace(old, new, 1), self.rsk)
                with self.assertRaisesRegex(ValueError, field):
                    compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_reverse_composition(self):
        other = self.page.replace(r"\evac^* \circ \evac", r"\evac \circ \evac^*")
        with self.assertRaisesRegex(ValueError, "order"):
            tableaux.extract(other, self.rsk)

    def test_rsk_reverse_complement(self):
        for arrow in ("rskArrow", "rskDualArrow"):
            old = r"\revCompl(\pi) " + "\\" + arrow
            self.assertIn(old, self.rsk)
            with self.assertRaisesRegex(ValueError, arrow):
                tableaux.extract(self.page, self.rsk.replace(old, r"\pi " + "\\" + arrow))


class DeformationExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "deformations.json").read_text())
        cls.pages = [(site / name).read_text() for name in
                     [cls.fixture["page"], *cls.fixture["related"]]]

    def test_one_change_per_normalization(self):
        for i, old, new, fragment in [
            (0, "2(1-t)^4", "2(1-t)^3", "hallLittlewood.htm#hallLittlewood421"),
            (1, "b_{21}b_{10}", "b_{21}b_{11}", "macdonaldP.htm#macdonaldP421"),
            (2, "6(a+1)^3(a+2)", "6(a+1)^3(a+3)", "jack.htm#jack421"),
            (3, "q+q^2+q^3+t+qt+t^2", "q+q^2+q^3+t+q^2t+t^2", "macdonaldH.htm#macdonaldH421"),
        ]:
            with self.subTest(page=fragment):
                pages = self.pages.copy()
                self.assertIn(old, pages[i])
                pages[i] = pages[i].replace(old, new, 1)
                rows = deformations.extract(*pages)
                with self.assertRaisesRegex(ValueError, fragment):
                    compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_smaller_normalizations(self):
        for i, old, new in [(0, r"\hallLittlewoodT_{(2,1)}", r"\hallLittlewoodH_{(2,1)}"),
                            (1, r"(1-t)G_{(1)}", r"G_{(1)}")]:
            with self.subTest(page=i):
                pages = self.pages.copy()
                self.assertIn(old, pages[i])
                pages[i] = pages[i].replace(old, new)
                with self.assertRaises(ValueError):
                    deformations.extract(*pages)

    def test_cumulant_sign_and_quotient(self):
        for i, old, new in [(5, r"-\schurS_{3211}.", r"+\schurS_{3211}."),
                            (3, r"\frac{q^3-1}{q-1}=1+q+q^2", r"\frac{q^3-1}{q-1}=1+q+q^3")]:
            with self.subTest(page=i):
                pages = self.pages.copy()
                self.assertIn(old, pages[i])
                pages[i] = pages[i].replace(old, new)
                rows = deformations.extract(*pages)
                with self.assertRaisesRegex(ValueError, "cumulant"):
                    compare({"printed": rows, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_graded_basis_parameter(self):
        for i, index in [(3, r"^{(k)}_\mu"), (4, r"^{(1)}_{11}")]:
            with self.subTest(page=i):
                pages = self.pages.copy()
                token = r"\kSchur" + index + "[X;t^{-1}]"
                self.assertIn(token, pages[i])
                pages[i] = pages[i].replace(token, token.replace("t^{-1}", "t"))
                with self.assertRaises(ValueError):
                    deformations.extract(*pages)

    def test_lost_coefficient_bracket(self):
        pages = self.pages.copy()
        pages[0] = pages[0].replace(r"[\monomial_{322}]\hallLittlewoodP", r"\hallLittlewoodP")
        with self.assertRaisesRegex(ValueError, "hall example"):
            deformations.extract(*pages)


class TableauSeries(unittest.TestCase):
    def test_change_in_alphabet_or_stretch(self):
        fixture = parse((EXAMPLES / "ssyt.json").read_text())
        pages = [(Path(os.environ["WWW_DIR"]) / page).read_text()
                 for page in [fixture["page"], *fixture["related"]]]
        for i, old, new in [(0, "2t+3t^2", "3t+2t^2"),
                            (0, "9z+9z^2", "9z+8z^2"),
                            (0, "19r^2+67r", "19r^2+68r"),
                            (0, "7n^2+10n", "7n^2+11n"),
                            (1, "1+16t+22t^2", "1+16t+21t^2"),
                            (2, "190t^3+113t^4", "189t^3+113t^4"),
                            (2, "t^2 h^*(Q;t)", "t^3 h^*(Q;t)"),
                            (3, "q^5+2q^6", "q^5+3q^6"),
                            (3, "(6,3,3)", "(6,0,0)"),
                            (4, r"r_i=\lambda_i", r"r_i=\lambda_1"),
                            (4, r"i\le\ell(\lambda)", r"i\le\mu_1"),
                            (4, "6,51,42,33", "6,51,42,32"),
                            (4, "20-6=14", "20-7=13"),
                            (5, "grid-column: 3\">$2$", "grid-column: 3\">$3$"),
                            (7, "6+2q+4q^2+2q^3", "6+3q+3q^2+2q^3"),
                            (7, "a_2=2.", "a_2=3."),
                            (6, "grid-column: 4\">$4$", "grid-column: 4\">$3$"),
                            (6, "(135,246)", "(136,245)"),
                            (6, "1,5,16,40,85", "1,5,16,41,85"),
                            (6, "h^*(t)=1+t^2", "h^*(t)=1+2t^2")]:
            with self.subTest(page=i, term=old):
                changed = pages.copy()
                self.assertIn(old, changed[i])
                changed[i] = changed[i].replace(old, new)
                with self.assertRaises(ValueError):
                    actual = ssyt.extract(*changed)
                    compare({"printed": actual, "reviewed": fixture["cases"]}, fixture)


class PosetExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = parse((EXAMPLES / "posets.json").read_text())
        cls.page = (Path(os.environ["WWW_DIR"]) / cls.fixture["page"]).read_text()

    def test_surjection_and_descent_polynomials(self):
        for old, new in [(r"xE_{P\oplus Q}(x)", r"E_{P\oplus Q}(x)"),
                         ("1+5t+2t^2", "1+4t+2t^2"),
                         ("8x^2+15x^3", "8x^2+14x^3")]:
            with self.subTest(term=old):
                self.assertIn(old, self.page)
                with self.assertRaises(ValueError):
                    actual = posets.extract(self.page.replace(old, new))
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_evaluation_point(self):
        changed = self.page.replace("x=-4600,", "x=-460,")
        with self.assertRaisesRegex(ValueError, "neggersStanleyConjecture"):
            compare({"printed": posets.extract(changed), "reviewed": self.fixture["cases"]},
                    self.fixture)

    def test_omitted_level_or_wrong_bound(self):
        for old, new in [(r"272\cdot288", r"27\cdot288"), ("5658000", "56580000"),
                         ("252/125", "251/125")]:
            with self.subTest(term=old):
                self.assertIn(old, self.page)
                with self.assertRaises(ValueError):
                    posets.extract(self.page.replace(old, new))


class TriangleExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "rows.json").read_text())
        cls.story = (site / cls.fixture["page"]).read_text()
        cls.stirling = (site / cls.fixture["related"][0]).read_text()

        cls.paths = (site / cls.fixture["related"][1]).read_text()

    def test_path_weight_coordinate(self):
        for old, new, field in [("1,2,5,0", "1,3,5,0", "height"),
                               ("1,6,5", "1,7,5", "column"),
                               (r"\end{vmatrix}=-1", r"\end{vmatrix}=1", "minor")]:
            with self.subTest(field=field):
                wrong = self.paths.replace(old, new)
                self.assertNotEqual(wrong, self.paths)
                actual = rows.extract(self.story, self.stirling, wrong)
                with self.assertRaisesRegex(ValueError, "paths.*" + field):
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_story_polynomial(self):
        wrong = self.story.replace("351 q^5", "352 q^5", 1)
        self.assertNotEqual(wrong, self.story)
        with self.assertRaisesRegex(ValueError, "disagree"):
            rows.extract(wrong, self.stirling, self.paths)

    def test_stirling_coefficient(self):
        wrong = self.stirling.replace("4400", "4401", 1)
        self.assertNotEqual(wrong, self.stirling)
        actual = rows.extract(self.story, wrong, self.paths)
        with self.assertRaisesRegex(ValueError, "stirling6.*coefficients"):
            compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_comb_coefficient(self):
        wrong = self.stirling.replace("-22354369153", "22354369153")
        actual = rows.extract(self.story, wrong, self.paths)
        with self.assertRaisesRegex(ValueError, "comb20.*linear"):
            compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_final_descent(self):
        wrong = self.stirling.replace("P_n(t)/t", "P_n(t)", 1)
        self.assertNotEqual(wrong, self.stirling)
        with self.assertRaisesRegex(ValueError, "expected a single"):
            rows.extract(self.story, wrong, self.paths)


class RelatedPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / f"{cls.suite}.json").read_text())
        cls.pages = [(site / name).read_text()
                     for name in [cls.fixture["page"], *cls.fixture["related"]]]

    def check_changed(self, page, token, replacement, field):
        with self.subTest(field=field):
            pages = self.pages.copy()
            pages[page] = pages[page].replace(token, replacement)
            self.assertNotEqual(pages, self.pages)
            actual = SUITES[self.suite].extract(*pages)
            with self.assertRaisesRegex(ValueError, field):
                compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)


class ChromaticExamples(RelatedPages):
    suite = "chromatic"

    def test_coloring_coefficients(self):
        for page, token, replacement, field in [
            (0, "q^2,", "q^3,", "fork.*M12"),
            (1, "t+2t^2+t^3", "t+3t^2+t^3", "triangle.*e31"),
            (1, r"\frac{t+t^2}{[3]_t}", r"\frac{t+t^3}{[3]_t}", "triangle.*p31"),
            (3, "-38076038", "-38076037", "star.*s33"),
            (3, r"37\binom m3", r"38\binom m3", "star.*products"),
            (2, r"2q\schurS_{21}+q^2", r"3q\schurS_{21}+q^2", "llt011.*s21"),
        ]:
            self.check_changed(page, token, replacement, field)

    def test_optional_breaks(self):
        # Moving a break leaves the coefficients unchanged, even if a
        # macro argument ends the first part of the sum.
        pages = self.pages.copy()
        marker = r"}\allowbreak{"
        pages[2] = pages[2].replace(r"\monomial_3+", r"\monomial_3" + marker + "{}+", 1)
        self.assertNotEqual(pages, self.pages)
        compare({"printed": chromatic.extract(*pages), "reviewed": self.fixture["cases"]},
                self.fixture)
        self.check_changed(2, r"(1+4q+q^2)\monomial_{111}", r"(1+5q+q^2)\monomial_{111}",
                           "all.*m111")

    def test_ascent_and_factorial_conventions(self):
        path, triangle, llt, bond, proof = self.pages
        for token in [r"(4-r)t", r"[4]_t!", r"(0,1,2,1)"]:
            with self.subTest(token=token), self.assertRaises(ValueError):
                chromatic.extract(path, triangle.replace(token, ""), llt, bond, proof)

    def test_path_specialization(self):
        for old, new in [(r"\frac32=3", r"\frac32=4"),
                         (r"3\elementaryE_3", r"2\elementaryE_3"),
                         (r"+\elementaryE_{21}", r"+2\elementaryE_{21}")]:
            changed = self.pages[-1].replace(old, new)
            self.assertNotEqual(changed, self.pages[-1])
            with self.subTest(old=old), self.assertRaisesRegex(ValueError, "path expansion"):
                chromatic.extract(*self.pages[:-1], changed)


class BoundaryExamples(RelatedPages):
    suite = "boundaries"

    def test_coefficients_and_support(self):
        for page, token, replacement, field in [
            (0, "q^3+2q", "q^3+3q", "domino.*spin"),
            (1, "52954525", "52954524", "larson.*whitney"),
            (2, r"-\key_{(1,0)}", r"+\key_{(1,0)}", "flag.*key"),
            (3, "2q^4+q^5+q^6", "3q^4+q^5+q^6", "almkvist.*counts"),
            (5, "268t+661t", "268t+662t", "parking3.*hStar"),
            (5, "8337823", "8337824", "chan.*magic2"),
            (5, "50450400", "50450401", "schubr.*magic2"),
            (4, r"\schurS_{411}", r"\schurS_{33}", "skew.*support"),
        ]:
            self.check_changed(page, token, replacement, field)

    def test_multiplicity_parameter(self):
        pages = self.pages.copy()
        pages[3] = pages[3].replace("is odd", "is even")
        self.assertNotEqual(pages, self.pages)
        with self.assertRaisesRegex(ValueError, "isodd"):
            boundaries.extract(*pages)


class ProofExamples(RelatedPages):
    suite = "proofcases"

    def test_graph_counts(self):
        for page, token, replacement, field in [
            (0, "87t+10", "88t+10", "balanced.*weights"),
            (0, "3t-4", "3t-3", "balanced.*delta"),
            (1, r"\frac1{4900}", r"\frac1{4901}", "rook.*cov"),
            (2, "6t+6t^2", "6t+7t^2", "triangle.*coefficients"),
            (5, "24q+12q^2", "24q+6q^2", "arrays.*marked"),
            (4, "7t^2+2t^3", "8t^2+2t^3", "signed.*coefficients"),
            (3, r"-8\forgotten", r"+8\forgotten", "stars.*double"),
        ]:
            self.check_changed(page, token, replacement, field)


class StatisticExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "statistics.json").read_text())
        cls.words = (site / cls.fixture["page"]).read_text()
        cls.graphs = (site / cls.fixture["related"][0]).read_text()

    def test_statistic_rows(self):
        for old, new in [("674t^2", "673t^2"), ("211t^2", "210t^2"),
                         ("933t^2", "933t^3"), ("D_{0,k}=1", "D_{0,k}=0")]:
            with self.subTest(term=old):
                wrong = self.words.replace(old, new, 1)
                self.assertNotEqual(wrong, self.words)
                with self.assertRaises(ValueError):
                    actual = statistics.extract(wrong, self.graphs)
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)

    def test_graph_rows(self):
        for old, new in [("1+5x+6x^2", "5x+6x^2"), ("S(4,2)=7", "S(4,2)=6"),
                         ("216t+396t^2", "216+396t^2")]:
            with self.subTest(term=old):
                wrong = self.graphs.replace(old, new, 1)
                self.assertNotEqual(wrong, self.graphs)
                with self.assertRaises(ValueError):
                    actual = statistics.extract(self.words, wrong)
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)


class CoefficientExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "coefficients.json").read_text())
        cls.pages = [(site / name).read_text() for name in
                     [cls.fixture["page"], *cls.fixture["related"], *coefficients.ASSETS]]

    def test_change(self):
        for index, old, new in [
            (0, "547a^2", "546a^2"),
            (1, r"H&#39;_{(r)}=r!a^r", r"H_{(r)}=r!a^r"),
            (1, r"h&#39;_\mu(s)&amp; j\in C", r"h_\mu(s)&amp;j\in C"),
            (2, "278187", "278186"),
            (3, "42,23,12,9,6", "42,23,12,8,7"),
            (4, "45 + 276*a + 547*a^2", "45 + 276*a + 546*a^2"),
        ]:
            with self.subTest(page=index, term=old):
                pages = self.pages.copy()
                self.assertIn(old, pages[index])
                pages[index] = pages[index].replace(old, new)
                with self.assertRaises(ValueError):
                    actual = coefficients.extract(*pages)
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)


class NonsymmetricExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(os.environ["WWW_DIR"])
        cls.fixture = parse((EXAMPLES / "nonsymmetric.json").read_text())
        cls.pages = [(site / name).read_text() for name in
                     [cls.fixture["page"], *cls.fixture["related"]]]

    def test_operator_and_index_order(self):
        for index, old, new in [
            (0, r"\schubert_{\omega\omega_0}(-\yvec)", r"\schubert_{\omega_0\omega}(-\yvec)"),
            (0, r"\schubert_{132}(-\yvec)", r"\schubert_{213}(-\yvec)"),
            (1, r"\schubert_{\omega \omega_0}(\yvec)", r"\schubert^q_{\omega \omega_0}(\yvec)"),
            (1, r"(x_1x_2+q_1)(y_1+y_2)", r"(x_1x_2+q_1)(y_1+y_1)"),
            (2, r"x_1^2x_2^2x_3+x_1^2x_2^3", r"x_1^2x_2^2x_3+x_1^3x_2^2"),
            (7, r"5+6\beta+2\beta^2", r"5+7\beta+2\beta^2"),
            (7, r"F_{\cap}&amp;=2+\beta", r"F_{\cap}&amp;=2+2\beta"),
            (8, r"\key_{3412}", r"\key_{4312}"),
            (8, "-1-1=-2", "-1+1=0"),
            (6, "3+4-2=5", "3+4-1=6"),
            (3, r"\sigma=(3,1,2)", r"\sigma=(2,1,3)"),
            (3, r"\slideF_{201}", r"\slideF_{210}"),
            (4, r"5+5\beta+\beta^2", r"5+4\beta+\beta^2"),
            (3, r"\atom_{12}(z)=z_1z_2^2", r"\atom_{12}(z)=z_1^2z_2"),
            (5, r"x_1+qA x_2", r"x_1+A x_2"),
            (5, r"A=(1-t)/(1-qt)", r"A=(1-q)/(1-qt)"),
            (4, r"+\beta x_1^2x_2^2", r"+\beta x_1x_2^2"),
        ]:
            with self.subTest(page=index, term=old):
                pages = self.pages.copy()
                self.assertIn(old, pages[index])
                pages[index] = pages[index].replace(old, new)
                with self.assertRaises(ValueError):
                    actual = nonsymmetric.extract(*pages)
                    compare({"printed": actual, "reviewed": self.fixture["cases"]}, self.fixture)


if __name__ == "__main__":
    unittest.main()

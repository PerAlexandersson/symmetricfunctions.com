"""Read the two strip products, hook normalization and seven filling weights."""

import re
from .rendered import Page, match, polynomial

CRATES = {"sym-poly-core": "sym-poly/core", "sym-poly-sym": "sym-poly/sym"}


def product(*polys):
    result = [1]
    for poly in polys:
        terms = [0] * (len(result) + len(poly) - 1)
        for i, a in enumerate(result):
            for j, b in enumerate(poly):
                terms[i + j] += a * b
        result = terms
    return result


def require(section, *tokens):
    for token in tokens:
        if token not in section:
            raise ValueError(f"expected {token!r} in the example")


def hall_case(html):
    text = Page(html).after("hallLittlewood421", "hallLittlewoodCauchy")
    require(text, r"(3)&\prec(4,1)\prec(4,2,1)", r"(3)&\prec(3,2)\prec(4,2,1)")
    values = {}
    for family in ("P", "Q"):
        prefix = re.escape(r"[\monomial_{322}]\hallLittlewood" + family + "_{421}&=")
        n, power = match(prefix + r"(\d+)\(1-t\)(?:\^([1-9]))?[,\.]", text)
        values[family] = product([int(n)], *([[1, -1]] * int(power or 1)))
    values["schur"] = int(match(r"K_\{421,322\}=(\d+)", text)[0])
    return values


def monic_case(html):
    text = Page(html).after("macdonaldP421", "macdonaldPEigenvectors")
    require(text, r"b_{ij}=\frac{1-q^it^{j+1}}{1-q^{i+1}t^j}")
    parts = match(r"\[\\monomial_\{322\}\]\\macdonaldP_\{421\}=([^.]*)\.", text)[0]
    weights = []
    for term in parts.split("+"):
        groups = match(r"^\\frac{((?:b_{\d\d})+)}{((?:b_{\d\d})+)}$", term)
        weights.append([sorted([int(i), int(j)] for i, j in re.findall(r"b_{(\d)(\d)}", group))
                        for group in groups])
    return {"factors": sorted(weights)}


def jack_case(html):
    text = Page(html).after("jack421", "jackSpecializations")
    require(text, r"(ai+j+1)/(ai+j+a)", r"\(\monomial_{322}\)in\(\jackJ_{421},\)")
    num = match(r"\[\\monomial_\{322\}\]\\jackP_\{421\}=\\frac{(\d+)\+(\d+)a}{\(1\+a\)\^2}", text)
    k, m = map(int, match(r"H_\{421\}=(\d+)\(a\+1\)\^3\(a\+(\d+)\)", text))
    scale, c, d, e = map(int, match(r"\\\[(\d+)\(a\+1\)\(a\+(\d+)\)\((\d+)\+(\d+)a\)\.", text))
    hook, p, j = map(int, match(r"(\d+)\\cdot(\d+)=(\d+)", text))
    return {"P": [list(map(int, num)), [1, 2, 1]],
            "hook": product([k], [1, 1], [1, 1], [1, 1], [m, 1]),
            "J": product([scale], [1, 1], [c, 1], [d, e]), "atOne": [p, hook, j]}


def degrees(term):
    if term == "1":
        return [0, 0]
    m = re.fullmatch(r"(q(?:\^(\d))?)?(t(?:\^(\d))?)?", term)
    if not term or not m:
        raise ValueError(f"unexpected q,t term {term!r}")
    return [int(m[i+1] or 1) if m[i] else 0 for i in (1, 3)]


def modified_case(html):
    text = Page(html).after("macdonaldH421", "macdonaldHSixFillings")
    n = int(match(r"n\(421\)=(\d+)", text)[0])
    require(text, r"u=t^{-1}", r"Y=X/(1-u)", r"\macdonaldH_{421}=t^" + str(n)
            + r"\macdonaldJ_{421}[Y;q,u]", r"x_1^6x_2",
            r"coefficientof\(\schurS_{61}\)in\(\macdonaldH_{421},\)")
    rows = match(r"giveweights\\\(([^.]+)\..*?middlerowgive\\\(([^,]+,[^,]+),\\\)"
                 r"andthetoppositiongives\\\(([^.]+)\.", text)
    result, at_zero = match(r"\\\[([qt+^\d]+)\.\\\]At\\\(q=0\\\)weobtain\\\(([t+^\d]+)\\\)", text)
    qt = []
    for i, j in map(degrees, result.split("+")):
        while len(qt) <= j:
            qt.append([])
        qt[j].extend([0] * (i + 1 - len(qt[j])))
        qt[j][i] += 1
    powers = [degrees(term)[1] for term in at_zero.split("+")]
    return {"n": n, "cells": [degrees(w) for row in rows for w in row.split(",")],
            "schur": qt, "atZero": [powers.count(i) for i in range(max(powers) + 1)]}


def cumulant_case(schur, modified):
    text = Page(schur, None).after("schurCumulant421", "schurHopfHierarchy")
    require(text, r"\kappa(\schurS_{321},\schurS_1)&=\schurS_{421}-\schurS_{321}\schurS_1",
            r"{(q-1)^{k-1}}")
    rhs, = match(r"&=([+\-\\\w{}]+)\.\\end{aligned}", text)
    terms = re.findall(r"([+-])\\schurS_{(\d+)}", rhs)
    if "".join(sign + r"\schurS_{" + part + "}" for sign, part in terms) != rhs:
        raise ValueError(f"unexpected Schur expansion {rhs}")
    support = sorted([list(map(int, part)), -1 if sign == "-" else 1] for sign, part in terms)

    text = Page(modified, None).after("macdonaldHCumulant421", "macdonaldHNonCommutative")
    require(text, r"\frac{\macdonaldH_{421}-\macdonaldH_{321}\macdonaldH_1}{q-1}",
            r"\schurS_{61}", r"q+q^2+q^3+t+qt+t^2", r"\[q+q^2+t+qt+t^2.\]")
    degree, constant, result = match(r"\\frac{q\^(\d)-(\d+)}{q-1}=([+q^\d]+)\.", text)
    require(text, r"\(q^" + degree + "-" + constant + r".\)")
    return {"schur": support, "raw": [-int(constant)] + [0]*(int(degree)-1) + [1],
            "normalized": polynomial(result, "q")}


def extract(hall, monic, jack, modified, kschur, schur):
    cases = []
    for key, reader, html in [("hall", hall_case, hall), ("monic", monic_case, monic),
                              ("jack", jack_case, jack), ("modified", modified_case, modified)]:
        try:
            values = reader(html)
        except ValueError as exc:
            raise ValueError(f"{key} example: {exc}") from exc
        target = [6, 1] if key == "modified" else [3, 2, 2]
        cases.append({"id": key, "input": [[4, 2, 1], target], "values": values})
    small = Page(hall).after("imathHallLittlewoodH", "hallLittlewoodDouble")
    require(small, r"H^{\imath}_{(2,1)}(\xvec;t,\theta)=\hallLittlewoodT_{(2,1)}(\xvec;t)",
            r"\hallLittlewoodT_{21}(\xvec;t)&=\schurS_{21}+t\schurS_3",
            r"\hallLittlewoodH_{21}(\xvec;t)&=t\schurS_{21}+\schurS_3")
    cases.append({"id": "reversal", "input": [[2,1],[3]],
                  "values": {"transformed": [0,1], "modified": [1]}})
    one = Page(monic).after("macdonaldJQuasi", "macdonaldPMulti")
    require(one, r"\macdonaldP_{(1)}=G_{(1)}", r"\macdonaldJ_{(1)}=(1-t)G_{(1)}",
            r"\macdonaldJ_\lambda&=\sum_{\operatorname{sort}(\alpha)=\lambda}c_\lambdaG_\alpha")
    cases.append({"id": "one", "input": [[1]], "values": {"P": [1], "J": [1,-1]}})
    graded = Page(kschur).after("kSchurMacdonaldTwoBoxes")
    require(graded, r"H_{11}[X;0,t]&=\kSchur^{(1)}_{11}[X;t]\\&=\schurS_{11}+t\schurS_2,",
            r"\macdonaldH_{11}[X;0,t]&=t\kSchur^{(1)}_{11}[X;t^{-1}]\\&=t\schurS_{11}+\schurS_2.")
    reverse = Page(modified).after("macdonaldHPositiveExpansions", "macdonaldHModelFormulas")
    require(reverse, r"C_{\mu,\lambda}(q,t)\,\kSchur^{(k)}_\mu[X;t^{-1}]",
            r"C_{\mu,\lambda}(q,t)&=t^{n(\lambda)}K^{(k)}_{\mu,\lambda}(q,t^{-1})")
    cases.append({"id": "graded", "input": [[1, 1], 1],
                  "values": {"transformed": [[1], [0, 1]], "modified": [[0, 1], [1]]}})
    cases.append({"id": "cumulant", "input": [[3, 2, 1], [1]],
                  "values": cumulant_case(schur, modified)})
    return cases

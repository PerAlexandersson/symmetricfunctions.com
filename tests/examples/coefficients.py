"""Read the displayed factors, the named download and two finite counts."""

from fractions import Fraction

from .rendered import Page, match, polynomial

CRATES = {"sym-poly-core": "sym-poly/core", "sym-poly-sym": "sym-poly/sym"}
DEPENDENCIES = {"num-rational": "0.4"}
ASSETS = ["files/jackStructureConstants6.m"]


def require(text, *tokens):
    for token in tokens:
        if text.count(token) != 1:
            raise ValueError(f"expected a single {token!r} in the coefficient example")


def shifted_samples(source, data):
    require(source, f'href="{ASSETS[0]}"')
    text = Page(source).after("jackShiftedLittlewoodRichardsonData")
    text = text.replace(r"\\&\quad{}", "").replace(r"\cdot", "")
    require(text, r"g^{42211}_{311,222}(a)&=192a^4(1+a)^2(3+a)(4+a)(1+2a)(2+3a)F(a)")
    tail, = match(r"F\(a\)&=([0-9+a^]+)", text)
    # Treat the downloaded Wolfram definitions as text. Never evaluate them.
    key = "JackJStructureConstant[{{3,1,1},{2,2,2},{4,2,2,1,1}}]:="
    raw = "".join(data.split())
    require(raw, key)
    value = raw.split(key)[1].split(";")[0].replace("*", "")
    if value != f"192a^4(1+a)^2(3+a)(4+a)(1+2a)(2+3a)({tail})":
        raise ValueError("the Jack download and printed formula disagree")
    coefficients = polynomial(tail, "a")
    samples = []
    for a in range(1, 17):
        factor = 192*a**4*(1+a)**2*(3+a)*(4+a)*(1+2*a)*(2+3*a)
        samples.append(str(factor*sum(c*a**i for i, c in enumerate(coefficients))))
    return samples


def extract(shifted, jack, ehrhart, newton, download):
    samples = shifted_samples(shifted, download)
    pieri = Page(jack).after("jackPieri", "jackChromaticPowerSumExpansion")
    require(pieri, r"h'_\mu(s)&j\inC", r"h_\mu(s)&j\notinC",
            r"h_\lambda(s)&j\inC", r"h'_\lambda(s)&j\notinC",
            r"H'_{(r)}=r!a^r", r"\frac{h_\lambda(s)h'_\mu(s)}{h'_\lambda(s)h_\mu(s)}",
            r"\langle\jackJ_{(1)}^2,\jackJ_{(2)}\rangle_a=2a^2",
            r"\jackP_{(2)}+\frac{2a}{a+1}\jackP_{(1,1)}")
    base = Page(ehrhart).after("ehrhartBaseFourteen", "ehrhartBoxSlicesAndSmoothPolytopes")
    require(base, r"k-\sum_{j=1}^5\left\lfloor\frac{13k}{14^j}\right\rfloor")
    heights = [int(match(rf"h\^\*_{j}&=(\d+)", base)[0]) for j in range(6)]
    linear, = match(r"gives\\\(([-0-9]+/\d+)", base)
    face = Page(newton).after("plethysmNewtonHole", "newtonSchubitopes")
    require(face, r"\elementaryE_{23}[\completeH_4]\)infivevariables",
            r"(41,24,14,8,5)\quad\text{and}\quad(43,22,10,10,7)\]eachoccuronce",
            r"Theirmidpoint\((42,23,12,9,6)\)ismissing", r"1,1,0,",
            r"Exactlyfourmonomialshaveweight\(18", r"\(21\)haveweightgreaterthan\(18")
    high, = match(r"producthasexponentvector\\\(\(([0-9,]+)\)", face)
    return [
        {"id": "shifted", "input": [[3,1,1],[2,2,2],[4,2,2,1,1]], "values": {"samples": samples}},
        {"id": "pieri", "input": [[1],1], "values": {
            "horizontal": [str(2*a*a) for a in range(1,17)],
            "vertical": [str(Fraction(2*a, a+1)) for a in range(1,17)]}},
        {"id": "base", "input": [14,5], "values": {"heights": heights, "linear": linear}},
        {"id": "face", "input": [23,4,5], "values": {
            "counts": [1,0,1], "high": list(map(int, high.split(","))), "tie": 4}},
    ]

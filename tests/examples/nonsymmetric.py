"""Read the displayed polynomials in the indicated variable order."""

import re
from .rendered import Page, match, polynomial

CRATES = {"sym-poly-multipoly": "sym-poly/multipoly",
          "sym-poly-core": "sym-poly/core", "combinatoric-core": "combinatoric-core"}


def terms(text, variables):
    """Parse sums of monomials with coefficient one and single-digit powers."""
    rows = []
    for part in text.split("+"):
        powers = []
        for variable in variables:
            factor = re.match(re.escape(variable) + r"(?:\^(\d))?", part)
            powers.append(int(factor[1] or 1) if factor else 0)
            if factor:
                part = part[factor.end():]
        if part or not any(powers) or powers in rows:
            raise ValueError(f"invalid monomial in {text!r}")
        rows.append(powers)
    return sorted(rows)


def display(html, anchor, end=None):
    # These examples use aligned equations, not tabular data.
    text = Page(html, None).after(anchor, end)
    return text.replace(r"\begin{aligned}", "").replace(r"\end{aligned}", "").replace(
        r"\\", "").replace("&", "").replace(r"\quad", "")


def cauchy(text, quantum):
    factor = r"\schubert^q" if quantum else r"\schubert"
    sign = "" if quantum else "-"
    pattern = (re.escape(factor) + r"_\{(\d+)\}\(\\xvec\)\\schubert_\{(\d+)\}\("
               + sign + r"\\yvec\)=(-?)([^.]+)\.\\\]")
    w, v, minus, product = match(pattern, text)
    x, y = match(r"^([^()]+|\([^()]+\))\(([^()]+)\)$", product)
    if x.startswith("("):
        x = x[1:-1]
    result = []
    for i, j, q in terms(x, ["x_1", "x_2", "q_1"]):
        for a, b in terms(y, ["y_1", "y_2"]):
            result.append([[i, j, a, b, q], -1 if minus else 1])
    return {"id": "quantum" if quantum else "ordinary", "input": list(map(int, w)),
            "values": {"second": list(map(int, v)), "terms": sorted(result)}}


def basements(html):
    text = Page(html, None).after("macdonaldEpermTwoBasements", "macdonaldEPermShape")
    for fragment in [r"A=(1-t)/(1-qt)", r"(1-q)A\neq0", r"\mu=(2,1)", r"x_1x_2",
                     r"R'_{\mu,\sigma}(q,t)"]:
        if fragment not in text:
            raise ValueError(f"missing basement formula {fragment}")
    first, = match(r"\\macdonaldE\^\{\(1,2\)\}_\{\(1,0\)\}&=x_1\+([qA]+)x_2,", text)
    second, = match(r"\\macdonaldE\^\{\(2,1\)\}_\{\(1,0\)\}&=x_2\+([qA]+)x_1\.", text)
    return {"id": "basements", "input": [[1,0],[2,1]],
            "values": {"rows": [["1", first], [second, "1"]]}}


def faces(html):
    text = Page(html, None).after("koganUnion", "koganFormula")
    top = match(r"\\lambda=\((\d),(\d),(\d)\)", text)
    counts = match(r"\\\((\d+)\+(\d+)-(\d+)=(\d+)\\\)", text)
    return {"id": "faces", "input": list(map(int, top)),
            "values": {"counts": list(map(int, counts))}}


def skyline(html):
    text = display(html, "keySkyline102", "keyRightKeys102")

    def triple(name):
        return list(map(int, match(re.escape(name) + r"=\((\d),(\d),(\d)\)", text)))

    index, expansion = match(r"\\key_\{(\d+)\}=([^.]+)\.\\\]", text)
    if list(map(int, index)) != triple(r"\alpha"):
        raise ValueError("inconsistent skyline index")
    variables = ["x_1", "x_2", "x_3"]
    key = terms(expansion, variables)
    table = re.findall(r"(\d\d)\((\d),(\d),(\d)\)", text)
    if sorted([int(a), int(b), int(c)] for _, a, b, c in table) != key:
        raise ValueError("skyline weights disagree with the expansion")
    for row, a, b, c in table:
        if [(row + "1").count(i) for i in "123"] != list(map(int, (a, b, c))):
            raise ValueError("wrong weight for top row " + row)
    slides = match(r"\\slideF_\{102\}=([^,]+),\\slideF_\{201\}=([^.]+)\.\\\]", text)
    return {"id": "skyline", "input": triple(r"\alpha"), "values": {
        "shape": triple(r"\gamma"), "basement": triple("w_0"),
        "partition": triple(r"\lambda"), "labels": triple(r"\sigma"),
        "terms": key, "slides": [terms(f, variables) for f in slides]}}


def set_faces(html):
    text = display(html, "lascouxFaceCount", "lascouxPipes")
    first, second, overlap = match(
        r"F_\{b=1\}=([^,]+),F_\{c=a\}=([^,]+),F_\{\\cap\}=([^.]+)\.", text)
    idx, total = match(r"\\lascoux\^\{\(\\beta\)\}_\{(\d+)\}\(1,1,1\)=([^.]+)\.", text)
    rows = []
    for formula in [first, second, overlap, total]:
        coeffs = polynomial(formula, r"\beta")
        rows.append(coeffs + [0] * (3 - len(coeffs)))
    return {"id": "setfaces", "input": list(map(int, idx)), "values": {"rows": rows}}


def extras(html):
    idx, a, b, c = match(r"\\lascoux\^\{\(\\beta\)\}_\{(\d+)\}\(1,1,1\)="
                         r"(\d+)\+(\d+)\\beta\+(\d*)\\beta\^2\.\\\]",
                         display(html, "lascouxSkyline021"))
    return {"id": "extras", "input": list(map(int, idx)),
            "values": {"counts": [int(a), int(b), int(c or 1)]}}


def strips(html):
    text = display(html, "keyStripsExample", "keyStripsDuality")
    beta, monomial, first, second, result = match(
        r"\[\\key_\{(\d+)\}\]\\,([^=]+)=(-?\d+)([+-]\d+)=(-?\d+)\.", text)
    alpha, = terms(monomial, ["x_1", "x_2", "x_3", "x_4"])
    if int(first) + int(second) != int(result):
        raise ValueError("the two strip contributions do not sum to the coefficient")
    return {"id": "strips", "input": [alpha, list(map(int, beta))],
            "values": {"coefficient": int(result)}}


def extract(schubert, variations, assaf, keys, lascoux, permuted, proof, set_proof, strip_proof):
    ordinary = display(schubert, "schubertCauchyFormula")
    quantum = display(variations, "schubertQuantumDoubleCauchyIdentity")
    for text, formula in [
        (ordinary, r"\prod_{i+j\leqn}(x_i-y_j)=\sum_{\omega\in\symS_n}"
                   r"\schubert_\omega(\xvec)\schubert_{\omega\omega_0}(-\yvec)."),
        (quantum, r"\sum_{\omega\in\symS_n}\schubert^q_\omega(\xvec)"
                  r"\schubert_{\omega\omega_0}(\yvec)=\schubert^q_{\omega_0}(\xvec;\yvec)."),
    ]:
        if formula not in text:
            raise ValueError("unexpected Cauchy identity")
    lock = display(assaf, "lockMoveExample")
    expansion = match(r"\\lock_\{\(0,2,3\)\}=([^.]+)\.\\\]", lock)[0]
    if r"\slideF_{(0,2,3)}\)omits\(x_1x_2^2x_3^2," not in lock:
        raise ValueError("missing slide comparison")
    key = display(keys, "keyAtom12")
    k = match(r"\\key_\{12\}\(z\)=\\pi_1\(z_1\^2z_2\)=([^.]+)\.\\\]", key)[0]
    atom = match(r"\\atom_\{12\}\(z\)=([^.]+)\.\\\)", key)[0]
    las = match(r"\\lascoux\^\{\(\\beta\)\}_\{12\}=\\pi_1\^\{\(\\beta\)\}"
                r"\(x_1\^2x_2\)=([^.]+)\.\\\]", display(lascoux, "lascoux12"))[0]
    return [
        cauchy(ordinary, False), cauchy(quantum, True), basements(permuted),
        faces(proof), set_faces(set_proof), skyline(keys), extras(lascoux), strips(strip_proof),
        {"id": "lock", "input": [0, 2, 3], "values": {
            "terms": terms(expansion, ["x_1", "x_2", "x_3"]), "slide122": 0}},
        {"id": "key", "input": [1, 2], "values": {
            "terms": terms(k, ["z_1", "z_2"]), "atom": terms(atom, ["z_1", "z_2"])}},
        {"id": "lascoux", "input": [1, 2], "values": {
            "terms": sorted([[a, b, c] for c, a, b in terms(las, [r"\beta", "x_1", "x_2"])])}},
    ]

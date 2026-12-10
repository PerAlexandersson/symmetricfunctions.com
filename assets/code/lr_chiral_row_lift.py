"""Finite-state verification of the chiral-4 row-lift lemma.

Tiles are written as (direction-L, direction-R, horizontal) triples.  The map
phi sends chiral-4 triangles to compiled Knutson--Tao triangle halves, where x
denotes the interior label of a KT rhombus.

The bottom/top word decoration language is:
  0 -> 0, x -> a;
  every maximal run 1^m -> either 1^m or 1 b^(m-1).

No upper-word transition is discarded: an inadmissible word enters BAD.
The verification proves that BAD is unreachable and that every recorded
partial filling has multiplicity one.

The script constructs the finite prefix automaton for lifting an arbitrary KT
row with an admissibly decorated bottom word.  Since the reachable state graph
is finite, the check covers rows of every length.
"""

from collections import defaultdict, deque

KT_UP = ("000", "111", "0x1", "10x", "x10")
KT_DOWN = ("000", "111", "10x", "x10", "0x1")

CH_UP = ("000", "01b", "0a1", "10a", "111", "a00", "aab", "ab1", "b10")
CH_DOWN = ("000", "b10", "011", "111", "aa1", "10a", "abb")

PHI_UP = {
    "000": "000",
    "01b": "111",
    "0a1": "0x1",
    "10a": "10x",
    "111": "111",
    "a00": "000",
    "aab": "0x1",
    "ab1": "0x1",
    "b10": "x10",
}
PHI_DOWN = {
    "000": "000",
    "b10": "x10",
    "011": "111",
    "111": "111",
    "aa1": "0x1",
    "10a": "10x",
    "abb": "0x1",
}


def step(q, kt, ch):
    """DFA transition for one horizontal edge; BAD is absorbing."""
    if q == "BAD":
        return "BAD"
    if kt == "0":
        return "N" if ch == "0" else None
    if kt == "x":
        return "N" if ch == "a" else None
    if q == "N":
        return "F" if ch == "1" else None
    if q == "F":
        return {"1": "U", "b": "P"}.get(ch)
    if q == "U":
        return "U" if ch == "1" else None
    if q == "P":
        return "P" if ch == "b" else None
    raise AssertionError(q)


def bottom_options(q, kt):
    return [ch for ch in "01ab" if step(q, kt, ch) is not None]


def pair_transitions(ch_left, out_state, ku, kd, ch_bottom):
    ans = []
    for cu in CH_UP:
        if PHI_UP[cu] != ku or cu[0] != ch_left or cu[2] != ch_bottom:
            continue
        for cd in CH_DOWN:
            if PHI_DOWN[cd] != kd or cd[1] != cu[1]:
                continue
            q = step(out_state, kd[2], cd[2])
            ans.append((cd[0], q if q is not None else "BAD"))
    return ans


def compact(mult):
    return tuple(
        sorted((left, q, min(2, count)) for (left, q), count in mult.items() if count)
    )


KT_PAIRS = tuple(
    (ku, kd) for ku in KT_UP for kd in KT_DOWN if ku[1] == kd[1]
)
assert len(KT_PAIRS) == 9

starts = {
    ("0", "N", (("0", "N", 1),)),
    ("1", "N", (("1", "N", 1),)),
}
reachable = set(starts)
queue = deque(starts)

while queue:
    kt_left, in_state, mult_tuple = queue.popleft()
    mult = {(left, q): count for left, q, count in mult_tuple}
    for ku, kd in KT_PAIRS:
        if ku[0] != kt_left:
            continue
        for ch_bottom in bottom_options(in_state, ku[2]):
            next_in = step(in_state, ku[2], ch_bottom)
            next_mult = defaultdict(int)
            for (ch_left, out_state), count in mult.items():
                for next_left, next_out in pair_transitions(
                    ch_left, out_state, ku, kd, ch_bottom
                ):
                    next_mult[(next_left, next_out)] = min(
                        2, next_mult[(next_left, next_out)] + count
                    )
            state = (kd[0], next_in, compact(next_mult))
            if state not in reachable:
                reachable.add(state)
                queue.append(state)

assert len(reachable) == 14, len(reachable)
assert all(out_state != "BAD" and count == 1
           for _kt_left, _in_state, alternatives in reachable
           for _ch_left, out_state, count in alternatives)

# The fourteen rows of the invariant table on the accompanying proof page.
expected = {
    ("0", "N", (("0", "N", 1),)),
    ("0", "F", (("a", "F", 1),)),
    ("0", "U", (("a", "P", 1),)),
    ("0", "P", (("a", "U", 1),)),
    *(("x", state, (("b", "N", 1),)) for state in "NFUP"),
    ("1", "N", (("1", "N", 1),)),
    ("1", "N", (("0", "F", 1), ("1", "F", 1))),
    ("1", "F", (("0", "F", 1), ("1", "F", 1))),
    ("1", "F", (("0", "U", 1), ("1", "U", 1))),
    ("1", "U", (("0", "U", 1), ("1", "U", 1))),
    ("1", "P", (("0", "U", 1), ("1", "U", 1))),
}
assert reachable == expected

final_cases = 0
for kt_left, in_state, mult_tuple in reachable:
    mult = {(left, q): count for left, q, count in mult_tuple}
    for ku in KT_UP:
        if ku[0] != kt_left or ku[1] not in "01":
            continue
        right = ku[1]
        for ch_bottom in bottom_options(in_state, ku[2]):
            total = 0
            for (ch_left, _out_state), count in mult.items():
                for cu in CH_UP:
                    if (
                        PHI_UP[cu] == ku
                        and cu[0] == ch_left
                        and cu[1] == right
                        and cu[2] == ch_bottom
                    ):
                        total = min(2, total + count)
            assert total == 1, (
                kt_left,
                in_state,
                mult_tuple,
                ku,
                ch_bottom,
                total,
            )
            final_cases += 1

assert final_cases == 22, final_cases

print("reachable prefix states:", len(reachable))
print("final cases:", final_cases)
print("inadmissible upper-word states: 0; all multiplicities: 1")
print("row-lift lemma verified for all row lengths")


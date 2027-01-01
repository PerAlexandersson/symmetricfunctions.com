(* Independent finite enumeration. The caller runs one local kernel. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["CatalanObjects`"];
coeffs[polynomial_] := CoefficientList[Expand[polynomial], t];
countPolynomial[degrees_List] := Total[t^degrees];
containedQ[smaller_, larger_] := Complement[smaller, larger] === {};
comparableQ[{i_, j_}, {r_, c_}] := i <= r && j <= c;

(* Z(M) = Sum[t^rk(F) P_(M/F)]. Every rank here is at most 4;
   contraction KL polynomials are linear, with the linear coefficient
   the number of corank-one flats minus the number of rank-one flats. *)
zAndFlats[ground_, bases_] := Module[{rank, flats, kl, r},
  rank[subset_] := Max[Length[Intersection[subset, #]] & /@ bases];
  r = rank[ground];
  flats = Select[Subsets[ground], Function[subset,
    AllTrue[Complement[ground, subset], rank[Append[subset, #]] > rank[subset] &]]];
  kl[flat_] := Module[{above, flatRank = rank[flat]},
    If[r - flatRank < 3, 1,
      above = Select[flats, containedQ[flat, #] &];
      1 + t (Count[rank /@ above, r - 1] - Count[rank /@ above, flatRank + 1])
    ]];
  {Expand[Total[(t^rank[#] kl[#]) & /@ flats]], Sort[Select[flats, rank[#] == 1 &]]}
];

boardCase[a_] := Module[{n, ground, allPairs, edges, board, allowed, top, cliques,
    endpoints, outer, inner, cells, qPoly, peakPoly, tabWords, nPoly, rPoly, bases,
    zPoly, orientations, sinkSets, sPoly, chi, wPoly, flats, values, peak},
  n = Length[a];
  ground = Range[n];
  allPairs = Subsets[ground, {2}];
  edges = Select[allPairs, #[[2]] - #[[1]] <= a[[#[[2]]]] &];
  board = Table[Max[Prepend[Cases[edges, {i, j_} :> j], i]], {i, ground}];
  allowed = Select[Permutations[ground], And @@ Thread[# <= board] &];
  top = Last[allowed];
  cliques = Select[Subsets[ground], # =!= {} && containedQ[Subsets[#, {2}], edges] &];
  cliques = SortBy[Select[cliques, Function[c,
      NoneTrue[cliques, c =!= # && containedQ[c, #] &]]], First];
  endpoints = {First[#], Last[#]} & /@ cliques;
  outer = Reverse[Last /@ endpoints - Range[Length[cliques]]];
  inner = Reverse[First /@ endpoints - Range[Length[cliques]]];
  cells = Flatten[Table[Table[{i, j}, {j, inner[[i]] + 1, outer[[i]]}],
      {i, Length[outer]}], 1];
  qPoly = countPolynomial[Count[Differences[#], _?(# > 0 &)] & /@ allowed];
  peak[w_] := Count[Partition[w, 3, 1], {x_, y_, z_} /; x < y && y > z];
  peakPoly = countPolynomial[peak /@ allowed];

  (* Enumerate all row-column increasing tableaux as orders of their cells. *)
  tabWords = Select[Permutations[cells], Function[order,
      NoneTrue[Subsets[order, {2}], comparableQ[Last[#], First[#]] &]]];
  nPoly = countPolynomial[Count[Differences[First /@ #], _?(# < 0 &)] & /@ tabWords];
  rPoly = countPolynomial[Length /@ Select[Subsets[cells], Function[rooks,
      NoneTrue[Subsets[rooks, {2}], (comparableQ[First[#], Last[#]] ||
          comparableQ[Last[#], First[#]]) &]]]];
  bases = Select[Subsets[ground, {Length[cliques]}], Function[basis,
    And @@ MapThread[containedQ[{#1}, #2] &, {basis, cliques}]]];
  If[(rPoly /. t -> 1) =!= Length[bases], Print["Basis count failed ", a]; Exit[1]];
  {zPoly, flats} = zAndFlats[ground, bases];

  orientations = Select[
    Table[MapThread[If[#2 === 1, Reverse[#1], #1] &,
      {edges, IntegerDigits[mask, 2, Length[edges]]}], {mask, 0, 2^Length[edges] - 1}],
    AcyclicGraphQ[Graph[ground, DirectedEdge @@@ #]] &];
  sinkSets = Complement[ground, First /@ #] & /@ orientations;
  sPoly = countPolynomial[Length /@ sinkSets];
  chi = Total[(-1)^Length[#] x^Length[ConnectedComponents[Graph[ground, UndirectedEdge @@@ #]]] & /@ Subsets[edges]];
  wPoly = Normal[Series[(1 - t)^(n + 1) Sum[(chi /. x -> k) t^k, {k, 0, n}],
      {t, 0, n}]];
  values = <|"board" -> board, "permutation" -> top, "cliques" -> endpoints,
    "shape" -> {outer, inner}, "Q" -> coeffs[qPoly], "P" -> coeffs[peakPoly],
    "S" -> coeffs[sPoly], "w" -> coeffs[wPoly], "N" -> coeffs[nPoly],
    "R" -> coeffs[rPoly], "Z" -> coeffs[zPoly]|>;
  If[n == 5, AssociateTo[values, {"flats" -> flats, "dependent" -> Complement[allPairs, bases]}]];
  <|"id" -> StringJoin[ToString /@ a], "input" -> a, "values" -> values|>
];

paths = Sort[DyckAreaLists[4]];
If[Length[paths] =!= 14, Exit[1]];
cases = boardCase /@ Append[paths, {0, 1, 2, 2, 3}];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

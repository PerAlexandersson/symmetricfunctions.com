PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["CombinatoricTools`"];
Needs["GraphTools`"];

cases = {};
add[id_, n_, poly_] := AppendTo[cases,
  <|"id" -> id, "input" -> {n}, "values" -> <|"coefficients" ->
    If[poly === 0, {0}, CoefficientList[Expand[poly], t]]|>|>];

(* Expand the two ordinary generating functions in the article. *)
s = 1-t;
delta = 1-4z+6s z^2-4s^2 z^3+s^2 z^4;
series132 = Normal@Series[(1-2s z+s (1-2t) z^2-Sqrt[delta])/(2t z (1-s z)), {z,0,8}];
series321 = Normal@Series[2/(1-2s z^2+Sqrt[1-4z+4s z^2]), {z,0,8}];
Do[
  add["b132-"<>ToString[n], n, Coefficient[series132,z,n]];
  add["b321-"<>ToString[n], n, Coefficient[series321,z,n]],
  {n,3,8}];

(* A forbidden triple begins at any entry with two larger entries to its right. *)
avoidPair[{}] = {{}};
avoidPair[a_List] := Flatten[Table[Prepend[#, x]& /@ avoidPair[DeleteCases[a,x]],
  {x, TakeLargest[a, Min[2, Length[a]]]}], 1];
add["pair-7", 7, Total[t^Count[Differences[#],v_/;v < -1]& /@ avoidPair[Range[7]]]];

(* PermutationCycles omits the fixed points. Test for them separately. *)
longQ[w_] := FreeQ[w-Range[Length[w]], 0] && FreeQ[First[PermutationCycles[w]], {_,_}, {1}];
Do[
  words = Select[Permutations[Range[n]],longQ];
  add["des-"<>ToString[n], n, Total[t^Length[DescentSet[#]]& /@ words]];
  add["exc-"<>ToString[n], n, Total[t^Excedances[#]& /@ words]],
  {n,0,8}];

add["path", 6, GraphMatchingPolynomial[PathGraph[Range[6]],t]];
edges = Flatten[Table[UndirectedEdge[i,4+j],{i,4},{j,i+1,4}]];
add["staircase", 4, GraphMatchingPolynomial[Graph[Range[8],edges],t]];
Do[
  ladder = If[n == 1, PathGraph[{1,2}], GridGraph[{2,n}]];
  add["ladder-"<>ToString[n], n, AcyclicSinkPolynomial[ladder,t]],
  {n,4}];

If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

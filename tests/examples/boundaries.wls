PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["NewTableaux`"];
Needs["SymmetricFunctions`"];
Needs["NonsymmetricPolynomials`"];

(* The columns of the heads in a horizontal domino strip increase
   strictly. Merge consecutive ribbons of equal label only in this case. *)
dominoes = BorderStripTableaux[{3,3}, 2];
spin[weight_] := Module[{cuts, allowed},
    cuts = Most[Accumulate[weight]];
    allowed[tab_] := Module[{heads = Max[Last /@ #]& /@ tab},
        AllTrue[Complement[{1,2},cuts], heads[[#]] < heads[[#+1]] &]];
    Total[q^Total[BSTHeightVector[#]]& /@ Select[dominoes, allowed]]
];
spins = spin /@ {{3},{2,1},{1,1,1}};
inversions = Expand[(q^3 (spins /. q -> 1/q)) /. q -> Sqrt[t]] /. t -> q;
If[!AllTrue[inversions, PolynomialQ[#,q]&], Exit[1]];

(* The complement of a rank-(76-j) flat is cyclic with nullity j
   in the rank-three dual. With at most three occupied classes,
   each occupied class needs at least two elements. Four occupied
   classes give a circuit after choosing one element from each. *)
block = (1+z)^26 - 1;
gen = (1 + (block-26z)/z)^3 + z block^3/z^3;
whitney = Reverse[CoefficientList[Expand[gen],z][[2;;4]]];

basis = KeyPolynomial[#,x]& /@ {{0,1},{1,0}};
coords = {a,b} /. First[SolveAlways[a basis[[1]]+b basis[[2]] == x[2],{x[1],x[2]}]];

counts = CoefficientList[Expand[Product[Sum[q^(i j),{j,0,2}],{i,1,2}]],q];
(* Remove one corner. Each smaller shape occurs once by the Pieri rule. *)
outer = {4,2,1};
smaller = Select[IntegerPartitions[6,3], Min[outer-PadRight[#,3]] >= 0 &];
If[ToSchurBasis[SkewSchurSymmetric[{outer,{1}}]] =!= Total[SchurSymbol /@ smaller], Exit[1]];
(* Count sorted triples by their orbit sizes, in positive coordinates. *)
lattice[m_] := Sum[If[i+j <= 12 m && i+j+k <= 15 m,
    6 / Times @@ (Factorial /@ Values[Counts[{i,j,k}]]), 0],
    {i,m,7 m},{j,m,i},{k,m,j}];
hStar = CoefficientList[Normal[Series[(1-t)^4 Sum[lattice[m] t^m, {m,0,3}], {t,0,3}]], t];
(* Chan, Eq. (10), in the excesses over 1 at positions 6 and 10. *)
parking[sixth_,tenth_] := Module[{u=sixth-1,v=tenth-1,z},
    z = (4092523257 u^2 - 7085907205 u v + 2512998575 v^2 +
         76581856260 u + 59386750150 v + 368426658600)/50450400;
    {Numerator[z], Denominator[z]}];
cases = {
  <|"id" -> "parking3", "input" -> {3,2,2}, "values" -> <|"hStar" -> hStar|>|>,
  <|"id" -> "chan", "input" -> {287,287}, "values" -> <|"magic2" -> parking[287,287]|>|>,
  <|"id" -> "schubr", "input" -> {188,228}, "values" -> <|"magic2" -> parking[188,228]|>|>,
  <|"id" -> "skew", "input" -> {outer,{1}}, "values" -> <|"support" -> SortBy[smaller, PadRight[#,3]&]|>|>,
  <|"id" -> "domino", "input" -> {3,3}, "values" -> <|
    "inversions" -> (CoefficientList[#,q]& /@ inversions),
    "spin" -> (CoefficientList[#,q]& /@ spins)|>|>,
  <|"id" -> "larson", "input" -> {1,26,26,26}, "values" -> <|"whitney" -> whitney|>|>,
  <|"id" -> "flag", "input" -> {2,2}, "values" -> <|"key" -> coords|>|>,
  <|"id" -> "almkvist", "input" -> {2,2}, "values" -> <|"counts" -> counts|>|>};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

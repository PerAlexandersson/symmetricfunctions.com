PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["NonsymmetricPolynomials`"];
Needs["NewTableaux`"];
check[test_] := If[!TrueQ[test], Exit[1]];
terms[f_, vars_] := Sort[List @@@ CoefficientRules[Expand[f], vars]];
support[f_, vars_] := Module[{rows = terms[f, vars]},
  check[AllTrue[rows, Last[#] == 1 &]];
  First /@ rows
];

(* Start at the quantum double polynomial of the longest permutation
   and take divided differences in y. Left multiplication swaps values. *)
qd[{3,2,1}] = (x[1] + y[2]) ((x[1] + y[1]) (x[2] + y[1]) + q[1]);
qd[w_] := Module[{i, f},
  i = First[FirstPosition[Differences[Ordering[w]], _?Positive]];
  f = qd[w /. {i -> i+1, i+1 -> i}];
  Cancel[(f - (f /. {y[i] -> y[i+1], y[i+1] -> y[i]}))/(y[i] - y[i+1])]
];
summand[w_, quantum_] := If[quantum,
  (qd[w] /. y[_] -> 0) SchubertPolynomial[Reverse[w], y],
  SchubertPolynomial[w, x] (SchubertPolynomial[Reverse[w], y] /. y[i_] :> -y[i])
];
cauchy[quantum_] := Module[{w = {2,3,1}, kernel, sum},
  kernel = If[quantum, qd[{3,2,1}], (x[1]-y[1])(x[1]-y[2])(x[2]-y[1])];
  sum = Total[summand[#, quantum] & /@ Permutations[Range[3]]];
  check[Expand[sum - kernel] === 0];
  <|"id" -> If[quantum, "quantum", "ordinary"], "input" -> w,
    "values" -> <|"second" -> Reverse[w],
      "terms" -> terms[summand[w, quantum], {x[1],x[2],y[1],y[2],q[1]}]|>|>
];

a = {0,2,3}; b = {1,2};
vars = Array[x, 3];
(* Use the Knop-Sahi and basement operators, then clear denominators. *)
mac[shape_,base_] := MacdonaldEPolynomial[shape,base,x,q,t];
label[c_] := Which[
    Together[c-1] === 0, "1",
    Together[(1-q t)c - (1-t)] === 0, "A",
    Together[(1-q t)c - q(1-t)] === 0, "qA",
    True, Exit[1]];
row[base_] := Module[{f = mac[{1,0},base]},
    check[Together[mac[{2,1},base] - x[1] x[2] f] === 0];
    label /@ (Coefficient[Expand[f], x[#]]& /@ {1,2})];
rows = row /@ {{1,2},{2,1}};
alpha = {1,0,2};
fillings = KeyFillings[alpha];
shape = SSAFShape[First[fillings]];
base = SSAFBasement[First[fillings]];
part = ReverseSort[alpha];
labels = Ordering[-alpha];
weights = support[KeyPolynomial[alpha,x],vars];
check[Sort[SSAFWeight /@ fillings] === weights];
check[Sort[SSAFWeight /@ SSAFillings[part,labels]] === weights];
slides = support[FundamentalSlidePolynomial[#,x],vars]& /@ {alpha,{2,0,1}};
check[Sort[Join @@ slides] === weights];
(* Test the two missing-letter conditions directly on tableau rows. *)
(* The integer argument takes partition weights only. Include all contents. *)
contents = Select[Tuples[Range[0,3],3], Total[#] == 3 &];
tabs = First /@ Flatten[SemiStandardYoungTableaux[{{2,1},{}},#]& /@ contents,1];
check[Length[tabs] == 8];
left = Select[tabs, FreeQ[Last[#],3]&];
right = Select[tabs, FreeQ[First[#],2]&];
both = Intersection[left,right];
either = Union[left,right];
check[Sort[Table[Count[Flatten[tab],j],{tab,either},{j,3}]] === weights];
extras = CoefficientList[LascouxPolynomial[{0,2,1},x,beta] /. x[_] -> 1,beta];
(* A set-valued filling chooses independent nonempty subsets in the boxes.
   Test all ordinary choices against the previously computed tableaux. *)
fills = Tuples[Rest[Subsets[Range[3]]],3];
choices[f_] := ({{#[[1]],#[[2]]},{#[[3]]}}& /@ Tuples[f]);
onFace[ts_] := Select[fills, SubsetQ[ts,choices[#]]&];
families = onFace /@ {left,right,both,either};
check[Union[families[[1]],families[[2]]] === families[[4]]];
weight[f_] := beta^(Length[Flatten[f]]-3) Times @@ (x /@ Flatten[f]);
check[Expand[Total[weight /@ Last[families]] - LascouxPolynomial[alpha,x,beta]] === 0];
counts = Table[Count[Length[Flatten[#]]& /@ family,3+j],{family,families},{j,0,2}];
stripKeys = ToKeyBasis[x[2]^2 x[3]^3 x[4]^5, x, 4];
cases = {
  <|"id" -> "strips", "input" -> {{0,2,3,5},{3,4,1,2}}, "values" -> <|
    "coefficient" -> Coefficient[stripKeys, KeySymbol[{3,4,1,2},x]]|>|>,
  <|"id" -> "setfaces", "input" -> alpha, "values" -> <|"rows" -> counts|>|>,
  <|"id" -> "extras", "input" -> {0,2,1}, "values" -> <|"counts" -> extras|>|>,
  <|"id" -> "faces", "input" -> {2,1,0}, "values" -> <|
    "counts" -> Length /@ {left,right,both,either}|>|>,
  <|"id" -> "skyline", "input" -> alpha, "values" -> <|
    "shape" -> shape, "basement" -> base, "partition" -> part, "labels" -> labels,
    "terms" -> weights, "slides" -> slides|>|>,
  <|"id" -> "basements", "input" -> {{1,0},{2,1}}, "values" -> <|"rows" -> rows|>|>,
  cauchy[False], cauchy[True],
  <|"id" -> "lock", "input" -> a, "values" -> <|
    "terms" -> support[LockPolynomial[a,x],vars],
    "slide122" -> Coefficient[FundamentalSlidePolynomial[a,x],x[1] x[2]^2 x[3]^2]|>|>,
  <|"id" -> "key", "input" -> b, "values" -> <|
    "terms" -> support[KeyPolynomial[b,x],Take[vars,2]],
    "atom" -> support[AtomPolynomial[b,x],Take[vars,2]]|>|>,
  <|"id" -> "lascoux", "input" -> b, "values" -> <|
    "terms" -> support[LascouxPolynomial[b,x,beta],{x[1],x[2],beta}]|>|>
};
check[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] =!= $Failed];
Exit[0];

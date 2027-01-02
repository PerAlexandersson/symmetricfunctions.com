(* Specialize the skew Schur function in the monomial basis.
   In the stretch case use Jacobi--Trudi with the alphabet fixed. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["SymmetricFunctions`"];
Needs["CombinatoricTools`"];
Needs["NewTableaux`"];
specialize[outer_, inner_] :=
    Expand[PrincipalSpecialization[SkewSchurSymmetric[{outer,inner}],1,r]];
numerator[f_, x_] := Module[{d = Exponent[f,x]},
  CoefficientList[Normal[Series[(1-z)^(d+1) Sum[(f /. x -> j) z^j, {j,0,d}],
                               {z,0,d}]],z]
];
alphabet[id_, outer_, inner_] := Module[{f = specialize[outer,inner], v},
  v = <|"W" -> numerator[Expand[f /. r -> m+1],m]|>;
  If[inner =!= {}, AppendTo[v, "counts" -> Table[f, {r,1,7}]]];
  <|"id" -> id, "input" -> {outer,inner}, "values" -> v|>
];
h[a_] := (a+1) (a+2)/2;
stretch = Expand[Det[{{h[2n],h[3n+1]},{h[n-1],h[2n]}}]];
If[!And @@ Table[(specialize[{3j,2j},{j}] /. r -> 3) === (stretch /. n -> j),{j,1,2}],
   Exit[1]];
(* Hook-content for the strict columns and MacMahon for weak arrays. *)
rect = Expand[Product[(m+1+j-i)/(8-i-j), {i,3}, {j,4}]];
grid = Expand[Product[(m+i+j-1)/(i+j-1), {i,3}, {j,4}]];
shape = {3,3,3};
content = {2,1,2,1,2,1};
tabs = SemiStandardYoungTableaux[{shape,{}},content];
step[t_] := Nest[SSYTKPromotion[#,Length[content]]&, t, 2];
fixed = Table[Length[Select[tabs,Nest[step,#,j] === # &]],{j,0,2}];
start = SelectFirst[tabs, First[#][[1]] === {1,1,4} &];
orbit = First /@ NestList[step,start,2];
sortedTabs = SemiStandardYoungTableaux[{shape,{}},ReverseSort[content]];
kf = Total[q^SSYTCharge[#] & /@ sortedTabs];
shift = (shape.shape - content.content)/2;
If[(kf /. q -> 1) =!= Length[tabs], Exit[1]];
(* Check the alternating sum by charge, generating strips by removal. *)
chargeSum[la_] := Total[q^SSYTCharge[#]& /@
    SemiStandardYoungTableaux[{la,{}},ConstantArray[1,Total[la]]]];
lambda = {4,3};
strips = Table[
  size = lambda[[j]] - j;
  inner = Delete[lambda,j] + (j-1);
  outer = Select[IntegerPartitions[6],
                 MemberQ[PartitionRemoveHorizontalStrip[#,size],inner]&];
  {size,outer,Total[chargeSum /@ outer]}, {j,2}];
rhs = Sum[(-1)^(j-1) q^strips[[j,1]] strips[[j,3]],{j,2}];
If[Expand[rhs - chargeSum[lambda]] =!= 0, Exit[1]];
swaps[id_, la_, mu_, nu_] := Module[{rows},
  rows = First /@ SemiStandardYoungTableaux[{la,mu},nu];
  <|"id" -> id, "input" -> {la,mu,nu},
    "values" -> <|"tableaux" -> Sort[DeleteCases[rows,None,Infinity]]|>|>
];
(* Count stretched tableaux as paths through a sequence of interlacing shapes. *)
stretched[k_] := First /@ SemiStandardYoungTableaux[
  {ConstantArray[2k,3],{}},ConstantArray[k,6]];
kostka = Prepend[Table[Length[stretched[k]],{k,1,4}],1];
(* Check both descriptions of the two exceptional tableaux. *)
mergeRows[a_,b_] := Sort[Join[a,b]];
sums = MapThread[mergeRows, #] & /@ Tuples[stretched[1],2];
exceptions = Complement[stretched[2],sums];
noPair[t_] := !MemberQ[Transpose[t],Complement[Range[6],First[Transpose[t]]]];
If[exceptions =!= Sort[Select[stretched[2],noPair]], Exit[1]];
series = Sum[kostka[[k+1]] z^k,{k,0,4}];
coeffs = CoefficientList[Normal[Series[(1-z)^5 series,{z,0,4}]],z];
(* Separate the two rows for the proper divisors of four. *)
residues[d_] := Module[{diagram, majors},
  diagram = If[d == 4, {{4,4},{}}, {{2d,d},{d}}];
  majors = Mod[SYTMajorIndex /@ StandardYoungTableaux[diagram],d];
  Table[Count[majors,i], {i,0,d-1}]
];
cycles = Table[residues[d][[1+Mod[1,d]]], {d,Divisors[4]}];
cases = {
  <|"id" -> "sieving", "input" -> {{1,1},4},
    "values" -> <|"cycles" -> cycles, "residues" -> residues[4]|>|>,
  swaps["straightSwap",{2,2,1},{},{1,1,2,1}],
  swaps["skewSwap",{3,3,2},{2},{2,3,1}],
  swaps["sortedSwap",{3,3,2},{2},{3,2,1}],
  <|"id" -> "hstar", "input" -> {{2,2,2},{1,1,1,1,1,1}},
    "values" -> <|"counts" -> kostka, "h" -> coeffs,
                  "ones" -> Sort[stretched[1]], "exceptions" -> exceptions|>|>,
  <|"id" -> "recurrence", "input" -> {lambda,7}, "values" -> <|
    "K" -> CoefficientList[rhs,q], "rows" -> (strips /. q -> 1)|>|>,
  <|"id" -> "promotion", "input" -> {shape,content,2},
    "values" -> <|"K" -> CoefficientList[kf,q], "fixed" -> fixed, "shift" -> shift,
                  "orbit" -> orbit|>|>,
  <|"id" -> "rectangle", "input" -> {{4,4,4},{}},
    "values" -> <|"W" -> numerator[rect,m], "h" -> numerator[grid,m]|>|>,
  alphabet["22",{2,2},{}], alphabet["32",{3,2},{}], alphabet["skew",{5,3},{2}],
  <|"id" -> "stretch", "input" -> {{3,2},{1},3},
    "values" -> <|"counts" -> Table[stretch,{n,0,5}], "h" -> numerator[stretch,n]|>|>
};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

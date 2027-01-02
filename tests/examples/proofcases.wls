PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["SymmetricFunctions`"];
Needs["GraphTools`"];

cases = {};
add[id_, input_, values_] := AppendTo[cases,
    <|"id" -> id, "input" -> input, "values" -> values|>];
check[test_] := If[!TrueQ[test], Exit[1]];

(* A direct sum of rank-two matroids with one long parallel class
   on each side. Freely extend by 7 and freely coextend by 1. *)
ground = Range[12];
left = {{2,3},{4},{5},{6}};
right = {{8},{9},{10,11,12}};
rank[groups_, b_] := Min[2, Count[groups, group_ /; IntersectingQ[group,b]]];
spans[b_] := rank[left,b] + rank[right,b] + Boole[MemberQ[b,7]] >= 4;
bases = Select[Subsets[ground,{5}], spans];
incidence = Table[Boole[MemberQ[b,i]], {b,bases}, {i,ground}];
weights = t^Total[Transpose[incidence][[10;;12]]];
classes = 1 + incidence[[All,7]] + 2 incidence[[All,1]];
polys = Table[Total[Pick[weights,classes,k]],{k,4}];
delta = Expand[polys[[2]] polys[[3]] - polys[[1]] polys[[4]]];

(* First put the chosen pair last. For each of the other ten axes,
   append the marginal sum as a third slice and move that axis to
   the end. The final four packed rows give all 3^10 comparisons. *)
tensor = Normal[SparseArray[Thread[(incidence+1)->1],ConstantArray[2,12]]];
marginal[a_] := Transpose[Append[a, Total[a]], RotateRight[ground]];
minimum[pair_] := Module[{order, a, b, c, d},
    order = Join[Complement[ground,pair],pair];
    {a,b,c,d} = ArrayReshape[Nest[marginal,Transpose[tensor,Ordering[order]],10],{4,3^10}];
    Min[b c-a d]
];
check[Min[minimum /@ Subsets[ground,{2}]] == 0];
add["balanced", {1,7,10,11,12}, <|"bases" -> Length[bases],
    "weights" -> (CoefficientList[#,t]& /@ polys),
    "delta" -> CoefficientList[delta,t], "values" -> {delta /. t->1, delta /. t->2}|>];

(* Count the admissible row/column sets from the two basis bounds. *)
allowed[b_] := With[{i=Boole[MemberQ[b,4]]},
    Length[Intersection[b,{5,6,7,8}]]+i <= 3 &&
    Length[Intersection[b,{1,2,3,10,11,12}]]+i <= 4];
rook = Select[Subsets[ground,{6}],allowed];
matrix = Table[Count[rook, b_ /; Boole[MemberQ[b,4]]==i && Boole[MemberQ[b,9]]==j],
    {i,0,1},{j,0,1}];
cov = Det[matrix]/Length[rook]^2;
add["rook", {4,9}, <|"bases" -> Length[rook], "counts" -> matrix,
    "cov" -> {Numerator[cov],Denominator[cov]}|>];

(* Compare the unsigned polynomial with the normalized Narayana formula. *)
Do[
    graph = Graph[Range[2r], Join[UndirectedEdge @@@ Subsets[Range[r],{2}],
                                Table[UndirectedEdge[i,i+r],{i,r}]]];
    row = CoefficientList[GraphMatchingPolynomial[graph,t],t];
    check[row == Table[Binomial[r+1,j] Binomial[r+1,j+1]/(r+1),{j,0,r}]];
    If[r==3,add["triangle",{4},<|"coefficients" -> row|>]],
    {r,1,3}];

(* Sum over all vertex labelings, including isolated vertices. *)
star[n_,power_] := Module[{poly,converted},
    poly = Total[(((x[#[[1]]]-x[#[[2]]]) (x[#[[1]]]-x[#[[3]]]))^power)& /@
        Permutations[Range[n]]];
    converted = PolynomialToSymmetricFunction[(-1)^power poly,x,ForgottenSymbol,n];
    Coefficient[converted,ForgottenSymbol[#]]& /@ IntegerPartitions[2 power]
];
add["stars",{3,4},<|"single" -> star[3,1],"double" -> star[4,2]|>];
(* Sum vertex signs over independent sets in the seven-vertex path. *)
sets = GraphIndependetSets[PathGraph[Range[7]]];
signed = Total[If[MemberQ[#,4],-1,1] t^Length[#]& /@ sets];
add["signed",{7,4},<|"coefficients" -> CoefficientList[signed,t]|>];
(* Enumerate all row supports of size at most two and count possible marks. *)
rows = Select[Tuples[{0,1},3],Total[#] <= 2 &];
arrays[n_] := Select[Tuples[rows,n], SameQ @@ Total[#]&];
counts[a_] := CoefficientList[Total[t^Total[First[Transpose[#]]]& /@ a],t];
marked = Total[Map[Function[a,Total[a[[All,1]]] t^Total[a[[All,1]]]],arrays[3]]];
add["arrays",{3,2},<|"two" -> counts[arrays[2]], "three" -> counts[arrays[3]],
  "marked" -> CoefficientList[marked,t]|>];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

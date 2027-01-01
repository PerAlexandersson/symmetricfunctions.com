(* Compare the two printed arm-leg products with the ordinary Macdonald
   calculation before using the same shape for its specializations. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["SymmetricFunctions`"];

shape = {4,2,1};
weight = {3,2,2};
input = {shape,weight};
mono[f_] := Factor[Coefficient[ToMonomialBasis[f], MonomialSymbol[weight]]];
check[test_] := If[!TrueQ[test], Exit[1]];
coeff[f_] := CoefficientList[Expand[f], t];
hp = mono[HallLittlewoodPSymmetric[shape,t]];
hq = hp Times @@ (Product[1-t^i, {i,#}]& /@ Values[Counts[shape]]);

factors = {{{{0,0}},{{2,0}}},{{{0,0},{1,1}},{{1,0},{2,1}}}};
b[{i_,j_}] := (1-q^i t^(j+1))/(1-q^(i+1) t^j);
strip[{up_,down_}] := (Times @@ (b /@ up))/(Times @@ (b /@ down));
mac = mono[MacdonaldPSymmetric[shape,q,t]];
check[Together[mac - Total[strip /@ factors]] === 0];
check[Together[(mac /. q -> 0) - hp] === 0];
check[Together[mac /. q -> t] === 2];

jp = mono[JackPSymmetric[shape,a]];
jj = mono[JackJSymmetric[shape,a]];
hook = JackLowerHook[shape,a];
check[Together[jp hook - jj] === 0];
jack[f_] := CoefficientList[Expand[f], a];

target = {6,1};
h = Coefficient[ToSchurBasis[MacdonaldHSymmetric[shape,q,t]],SchurSymbol[target]];
(* A single 2 at row r, column c (French) attacks the cells to its right.
   Above row 1 the descent cancels these pairs and leaves c-1 below. *)
cells = Flatten[Table[If[r == 1, {shape[[r]] - c,0},
    {c-1, Count[shape[[r;;]], x_ /; x >= c]}],
    {r,Length[shape]}, {c,shape[[r]]}],1];
check[Expand[Total[(q^First[#] t^Last[#]&) /@ cells] - 1 - h] === 0];
small[f_] := coeff[Coefficient[ToSchurBasis[f],SchurSymbol[{3}]]];
one[f_] := coeff[Coefficient[ToMonomialBasis[f],MonomialSymbol[{1}]]];
graded = ToSchurBasis[kSchurSymmetric[{1,1},1,t]];
column = ToSchurBasis[MacdonaldHSymmetric[{1,1},q,t]];
check[Expand[graded - ToSchurBasis[HallLittlewoodTSymmetric[{1,1},t]]] === 0];
check[Expand[column - t (graded /. t -> 1/t)] === 0];
two[f_] := (coeff[Coefficient[f,SchurSymbol[#]]]& /@ {{1,1},{2}});
(* Form both products in full before extracting any coefficients. *)
stair = {3,2,1};
diff[f_] := ToSchurBasis[Expand[f[shape] - f[stair] f[{1}]]];
ordinary = diff[SchurSymbol];
partitions = SortBy[IntegerPartitions[Total[shape]], PadRight[#, Total[shape]]&];
support = Select[partitions, Coefficient[ordinary, SchurSymbol[#]] != 0&];
macH[p_] := MacdonaldHSymmetric[p,q,t];
raw = Expand[Coefficient[diff[macH], SchurSymbol[target]]];
normalized = Cancel[raw/(q-1)];
check[FreeQ[raw,t] && PolynomialQ[normalized,q]];
cases = {
  <|"id" -> "cumulant","input" -> {stair,{1}},"values" -> <|
    "schur" -> ({#,Coefficient[ordinary, SchurSymbol[#]]}& /@ support),
    "raw" -> CoefficientList[raw,q],"normalized" -> CoefficientList[normalized,q]|>|>,
  <|"id" -> "graded","input" -> {{1,1},1},"values" -> <|
    "transformed" -> two[graded],"modified" -> two[column]|>|>,
  <|"id" -> "reversal","input" -> {{2,1},{3}},"values" -> <|
    "transformed" -> small[HallLittlewoodTSymmetric[{2,1},t]],
    "modified" -> small[HallLittlewoodMSymmetric[{2,1},t]]|>|>,
  <|"id" -> "one","input" -> {{1}},"values" -> <|
    "P" -> one[MacdonaldPSymmetric[{1},q,t]],"J" -> one[MacdonaldJSymmetric[{1},q,t]]|>|>,
  <|"id" -> "hall","input" -> input,"values" -> <|
    "P" -> coeff[hp],"Q" -> coeff[hq],"schur" -> (hp /. t -> 0)|>|>,
  <|"id" -> "monic","input" -> input,"values" -> <|"factors" -> factors|>|>,
  <|"id" -> "jack","input" -> input,"values" -> <|
    "P" -> (jack /@ {Numerator[jp],Denominator[jp]}),
    "hook" -> jack[hook],"J" -> jack[jj],"atOne" -> ({jp,hook,jj} /. a -> 1)|>|>,
  <|"id" -> "modified","input" -> {shape,target},"values" -> <|
    "n" -> Range[0,Length[shape]-1].shape,"cells" -> cells,
    "schur" -> (CoefficientList[#,q]& /@ coeff[h]),"atZero" -> coeff[h /. q -> 0]|>|>
};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

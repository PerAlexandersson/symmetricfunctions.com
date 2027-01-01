PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["PermutationTools`"];

series = Normal@Series[(1+q+2q t-2q t^2)/(1-t-3q t^2+2q t^3), {t,0,9}];
stories = Table[
  row = CoefficientList[Coefficient[series,t,n],q];
  <|"id" -> "story"<>ToString[n],"input" -> {n},"values" -> <|"coefficients" -> row|>|>,
  {n,0,9}];

p = 1;
words = Table[
  p = Expand[(2n-1)t p+t(1-t)D[p,t]];
  row = BinCounts[Count[Differences[#],_?Negative]& /@ StirlingPermutations[n],{0,n,1}];
  If[Prepend[row,0] =!= CoefficientList[p,t], Exit[1]];
  <|"id" -> "stirling"<>ToString[n],"input" -> {n},
    "values" -> <|"coefficients" -> row,"withFinal" -> CoefficientList[p,t]|>|>,
  {n,6}];
(* The paper uses positive B_1. Check also with binomial inversion
   of the Stirling recurrence, whose Ehrhart numerator omits t. *)
linear = 20 + 1/2 + Sum[BernoulliB[j]/j, {j,2,20}];
Do[p = Expand[(2n-1)t p+t(1-t)D[p,t]], {n,7,20}];
fromRows = HarmonicNumber[40] + Sum[
    (-1)^(j-1) Coefficient[p,t,j+1]/(j Binomial[40,j]),{j,1,19}];
If[linear =!= fromRows, Exit[1]];
cases = Join[stories,words,{<|"id" -> "comb20","input" -> {20},
  "values" -> <|"linear" -> {Numerator[linear],Denominator[linear]}|>|>}];
(* Transfer one step from each possible height. Rows index starting heights. *)
step[weight_] := IdentityMatrix[3] + DiagonalMatrix[weight, 1];
height = First[MatrixPower[step[{1, 5}], 2]];
column = First[step[{1, 1}].step[{5, 5}]];
minor = Det[ToeplitzMatrix[height[[{2, 3}]], height[[{2, 1}]]]];
AppendTo[cases, <|"id" -> "paths", "input" -> {2, 1, 5},
  "values" -> <|"height" -> height, "column" -> column, "minor" -> minor|>|>];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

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
cases = Join[stories,words];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

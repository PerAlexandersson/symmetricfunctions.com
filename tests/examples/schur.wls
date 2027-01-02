(* Compare the two fillings with basis changes and Hall products. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["SymmetricFunctions`"];
Needs["CombinatoricTools`"];
Needs["NewTableaux`"];

shape = {4, 2, 1};
weight = {3, 2, 2};
dual = ConjugatePartition[shape];
tableaux = Sort[First /@ SemiStandardYoungTableaux[{shape, {}}, weight]];
h = CompleteHSymbol[weight];
e = ElementaryESymbol[weight];
kostka = KostkaCoefficient[#, weight] & /@ {shape, dual};
If[Length[tableaux] =!= First[kostka], Exit[1]];
If[(Coefficient[ToMonomialBasis[SchurSymbol[#]], MonomialSymbol[weight]] & /@
      {shape, dual}) =!= kostka, Exit[1]];
hall = {HallInnerProduct[h, SchurSymbol[shape]],
        HallInnerProduct[e, SchurSymbol[dual]],
        HallInnerProduct[e, SchurSymbol[shape]]};
If[hall =!= {Coefficient[ToSchurBasis[h], SchurSymbol[shape]],
             Coefficient[ToSchurBasis[e], SchurSymbol[dual]],
             Coefficient[ToSchurBasis[e], SchurSymbol[shape]]}, Exit[1]];
indices = Table[Max[-1, shape[[i]] - i + j], {i, Length[shape]}, {j, Length[shape]}];
values = <|"conjugate" -> dual, "tableaux" -> tableaux, "kostka" -> kostka,
           "hall" -> hall, "indices" -> indices|>;
cases = {<|"id" -> "421", "input" -> {shape, weight}, "values" -> values|>};
repeated = {4, 4, 1};
specializations = PrincipalSpecialization[#[repeated], 1, 4] & /@
    {MonomialSymbol, ForgottenSymbol, PowerSumSymbol, CompleteHSymbol, ElementaryESymbol};
parts = IntegerPartitions[4];
matrix[convert_, symbol_] := Table[
    Coefficient[convert[SchurSymbol[lambda]], symbol[mu]], {lambda, parts}, {mu, parts}];
cases = Join[cases, {
    <|"id" -> "normalization", "input" -> {{4, 4}, {5, 2, 1}, 3},
      "values" -> <|"denominators" -> (PrincipalSpecialization[CompleteHSymbol[#], 1, 3] & /@
                                       {{4, 4}, {5, 2, 1}})|>|>,
    <|"id" -> "repeated", "input" -> {repeated, 4},
      "values" -> <|"specializations" -> specializations|>|>,
    <|"id" -> "degree4", "input" -> parts,
      "values" -> <|"h" -> matrix[ToCompleteHBasis, CompleteHSymbol],
                    "e" -> matrix[ToElementaryEBasis, ElementaryESymbol]|>|>
}];
g[k_, m_] := ToSchurBasis[PetrieSymmetric[k, m]];
coefficients[f_, basis_, n_] := Select[
    {#, Coefficient[f, basis[#]]} & /@ Reverse[IntegerPartitions[n]], Last[#] != 0 &];
modular[k_, lambda_] := ToSchurBasis[Expand[Det[Table[
    If[j < i - lambda[[i]], 0, g[k, lambda[[i]] - i + j]],
    {i, Length[lambda]}, {j, Length[lambda]}]]]];
target = {2, 2, 2, 1};
product = ToSchurBasis[Expand[g[3, 4] ToSchurBasis[PowerSumSymbol[{3}]]]];
boundary = modular[5, {3, 2, 1}];
If[Expand[boundary - SchurSymbol[{3, 2, 1}] +
    ToSchurBasis[PowerSumSymbol[{5}] CompleteHSymbol[{1}]]] =!= 0, Exit[1]];
mono = ToMonomialBasis[boundary];
cases = Join[cases, {
    <|"id" -> "petrie8", "input" -> {4, 8},
      "values" -> <|"monomial" -> coefficients[PetrieSymmetric[4, 8], MonomialSymbol, 8],
                    "schur" -> coefficients[g[4, 8], SchurSymbol, 8]|>|>,
    <|"id" -> "power3", "input" -> {3, 4, 3, target},
      "values" -> <|"schur" -> coefficients[g[3, 4], SchurSymbol, 4],
                    "product" -> Coefficient[product, SchurSymbol[target]]|>|>,
    <|"id" -> "boundary", "input" -> {5, {3, 2, 1}},
      "values" -> <|"monomial" -> ({#, Coefficient[mono, MonomialSymbol[#]]} & /@
                                   {{5, 1}, {6}})|>|>,
    <|"id" -> "modular", "input" -> {4, {4, 4}},
      "values" -> <|"schur" -> coefficients[modular[4, {4, 4}], SchurSymbol, 8]|>|>
}];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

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
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

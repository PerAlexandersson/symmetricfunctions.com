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
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

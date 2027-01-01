(* Specialize the skew Schur function in the monomial basis.
   In the stretch case use Jacobi--Trudi with the alphabet fixed. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["SymmetricFunctions`"];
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
cases = {
  alphabet["22",{2,2},{}], alphabet["32",{3,2},{}], alphabet["skew",{5,3},{2}],
  <|"id" -> "stretch", "input" -> {{3,2},{1},3},
    "values" -> <|"counts" -> Table[stretch,{n,0,5}], "h" -> numerator[stretch,n]|>|>
};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

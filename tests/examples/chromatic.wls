PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["CombinatoricTools`"];
Needs["SymmetricFunctions`"];
Needs["CatalanObjects`"];
Needs["UnicellularChromatics`"];

cases = {};
add[id_, input_, values_] := AppendTo[cases,
    <|"id" -> id, "input" -> input, "values" -> Map[CoefficientList[Expand[#],q]&, values]|>];
m[f_, p_] := Coefficient[ToMonomialBasis[f], MonomialSymbol[p]];
s[f_, p_] := Coefficient[ToSchurBasis[f], SchurSymbol[p]];
e[f_, p_] := Coefficient[ToElementaryEBasis[f], ElementaryESymbol[p]];

path = ChromaticSymmetric[{0,1,1},q];
add["path",{0,1,1},<|"m21" -> m[path,{2,1}], "m111" -> m[path,{1,1,1}],
    "s21" -> s[path,{2,1}], "s111" -> s[path,{1,1,1}],
    "e21" -> e[path,{2,1}], "e3" -> e[path,{3}]|>];

edges = {{1,2},{1,3}};
fork = GraphChromaticSymmetricPolynomial[edges,3,x,q];
add["fork", edges, <|
    "M21" -> Coefficient[Coefficient[fork,x[1],2],x[2],1],
    "M12" -> Coefficient[Coefficient[fork,x[1],1],x[2],2]|>];

Do[
  llt = UnicellularLLTSymmetric[area,q];
  If[area === {0,1,1}, add["all",area,<|"m3" -> m[llt,{3}],
      "m21" -> m[llt,{2,1}], "m111" -> m[llt,{1,1,1}]|>]];
  add["llt" <> StringJoin[ToString /@ area], area, <|
      "s3" -> s[llt,{3}], "s21" -> s[llt,{2,1}], "s111" -> s[llt,{1,1,1}]|>],
  {area, {{0,0,0},{0,0,1},{0,1,1},{0,1,2}}}];

area = {0,1,2,1};
g = ChromaticSymmetric[area,q];
c31 = e[g,{3,1}];
c4 = e[g,{4}];
prob[p_, c_] := Cancel[c / (Times @@ (qFactorial[#,q]& /@ p))];
probs = {prob[{3,1},c31], prob[{4},c4]};
If[Together[Total[probs]] =!= 1, Exit[1]];
{p31, p4} = Cancel[(1+q+q^2) #]& /@ probs;
add["triangle", area, <|"m211" -> m[g,{2,1,1}], "m1111" -> m[g,{1,1,1,1}],
    "e31" -> c31, "e4" -> c4, "p31" -> p31, "p4" -> p4|>];
(* In two variables, isolate s33 from the middle monomial and its neighbor. *)
star[0] = 1;
star[r_Integer] := star[r] = Expand[Sum[(-1)^(r-j+1) Binomial[r,j] star[j]
    Sum[x^i y^(r-j-i),{i,0,r-j}],{j,0,r-1}]];
s33[f_] := Coefficient[Coefficient[Expand[f],x,3],y,3] -
    Coefficient[Coefficient[Expand[f],x,4],y,2];
part[d_] := Binomial[78,d] star[d];
AppendTo[cases,<|"id" -> "star","input" -> {78,3},"values" -> <|
    "products" -> {s33[star[3]^2],s33[star[2] star[4]]},
    "s33" -> s33[part[3]^2-part[2] part[4]]|>|>];
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

(* Ordinary and dual insertion use different tie rules. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["NewTableaux`"];

Do[
  {p, q} = BiwordRSK[perm];
  rc = n + 1 - Reverse[perm];
  expected = SYTEvacuation /@ {p, q};
  If[BiwordRSK[rc] =!= expected || BiwordRSKDual[rc] =!= expected, Exit[1]],
  {n, 1, 6}, {perm, Permutations[Range[n]]}];

hook[i_] := YoungTableau[{DeleteCases[Range[4], i], {i}}];
second[t_] := First[t][[2, 1]];
images[f_] := (second[f[hook[#]]] & /@ Range[2, 4]);
t = hook[2];
four = SYTPromotion[t, 4];
If[four =!= SYTEvacuationDual[SYTEvacuation[t]], Exit[1]];
actions = <|"promotion" -> images[SYTPromotion], "evacuation" -> images[SYTEvacuation],
  "dual" -> images[SYTEvacuationDual], "four" -> second[four],
  "opposite" -> second[SYTEvacuation[SYTEvacuationDual[t]]]|>;

m = 3;
u = {1, 1, 2, 2, 3};
v = {1, 3, 1, 3, 2};
rows = {m + 1 - Reverse[u], Reverse[v]};
pairs = <|"ordinary" -> (First /@ BiwordRSK[u, v]), "transformed" -> rows,
          "dual" -> (First /@ BiwordRSKDual[rows])|>;
cases = {<|"id" -> "31", "input" -> {{3, 1}, 2}, "values" -> actions|>,
         <|"id" -> "biword", "input" -> {m, u, v}, "values" -> pairs|>};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["ShiftedSymmetricFunctions`"];
Needs["SymmetricFunctions`"];
Needs["CombinatoricTools`"];

(* Use the recursion on an interval of partitions, symbolically in a. *)
mu={3,1,1}; nu={2,2,2}; lam={4,2,2,1,1};
sub[x_,y_] := And@@Thread[PadRight[x,5]<=PadRight[y,5]];
ss = Select[Join@@Table[IntegerPartitions[j],{j,6,10}],Length[#]<=5&&sub[nu,#]&&sub[#,lam]&];
cc[x_,y_] := cc[x,y] = Which[
  !sub[mu,y] || !sub[x,y], 0,
  x===y, ShiftedJackPEvaluate[mu,y,a],
  True, Together[(
    Total[JackPsiPrime[{#,x},a]cc[#,y]&/@Select[ss,Total[#]==Total[x]+1&&sub[x,#]&]]
    - Total[JackPsiPrime[{y,#},a]cc[x,#]&/@Select[ss,Total[#]==Total[y]-1&&sub[#,y]&]]
  )/(Total[y]-Total[x])]];
f = Factor[cc[nu,lam]*JackUpperHook[lam,a]*JackLowerHook[mu,a]*JackLowerHook[nu,a]];
printed = 192 a^4 (1+a)^2 (3+a) (4+a) (1+2a) (2+3a) (45+276a+547a^2+426a^3+134a^4+12a^5);
If[Expand[f-printed]=!=0, Exit[1]];

(* Orthogonal projection divides by the squared norm. *)
horizontal = Together[JackInnerProduct[JackJSymmetric[{1},a]^2, JackJSymmetric[{2},a], a]];
col = JackPSymmetric[{1,1},a];
vertical = Together[JackInnerProduct[JackPSymmetric[{1},a]^2, col, a]/JackInnerProduct[col,col,a]];
If[Together[horizontal-2a^2]=!=0 || Together[vertical-2a/(a+1)]=!=0, Exit[1]];
samples[expr_] := Table[ToString[expr/.a->i,InputForm],{i,1,16}];

(* Heights by floor sums and the linear coefficient in the binomial basis. *)
v = Range[0,14^5-1];
g = v-Total[Table[Quotient[13 v,14^j],{j,1,5}]];
h = BinCounts[g,{0,6,1}];
linear = Coefficient[Sum[h[[j+1]]Product[t+i-j,{i,5}]/5!,{j,0,5}],t,1];

(* Pick the top weight terms of h_4 and choose the remaining terms on the boundary. *)
m = Select[Tuples[Range[0,4],5],Total[#]==4&];
p = {41,24,14,8,5}; r = {43,22,10,10,7}; w = {9,5,3,2,0};
cut = Last[TakeLargest[m.w,23]];
high = Select[m,#.w>cut&];
tie = Select[m,#.w==cut&];
sums = Counts[Total/@Subsets[tie,{23-Length[high]}]];
counts = Lookup[sums,Key[#-Total[high]],0]& /@ {p,(p+r)/2,r};
cases = {
  <|"id"->"shifted", "input"->{mu,nu,lam}, "values"-><|"samples"->samples[f]|>|>,
  <|"id"->"pieri", "input"->{{1},1}, "values"-><|"horizontal"->samples[horizontal],
    "vertical"->samples[vertical]|>|>,
  <|"id"->"base", "input"->{14,5}, "values"-><|"heights"->h,"linear"->ToString[linear,InputForm]|>|>,
  <|"id"->"face", "input"->{23,4,5}, "values"-><|"counts"->counts,"high"->Total[high],"tie"->Length[tie]|>|>};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

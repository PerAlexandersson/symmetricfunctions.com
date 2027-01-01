(* Independent weak maps for the 175-element example, shuffles for the 158-element example. *)
a = Join[ConstantArray[1,6],ConstantArray[2,16]];
b = {10,10,10,10,10,10,11,12,1,1,1,12,1,1,1,19,1,1,1,12,1,1};
n = Total[a+b];
d = n-Length[a];
(* Weak maps to [0,d]. At previous maximum i, the difference of powers
   counts assignments to r independent vertices with new maximum j. *)
transfer[r_] := transfer[r] = Table[If[j<i,0,(j-i+1)^r-(j-i)^r],{i,0,d},{j,0,d}];
delta = UnitVector[d+1,1];
prefix[l_] := Fold[#1.transfer[#2]&,delta,l];
joint = Outer[Times,prefix[Take[a,6]],prefix[Take[b,6]]];
Do[
  (* Push the second maximum up to the first if needed. *)
  cut = MapIndexed[Function[{v,ix},With[{i=First[ix]},
    Join[ConstantArray[0,i-1],{Total[Take[v,i]]},Drop[v,i]]]],joint];
  joint = cut.transfer[b[[i]]];
  If[i<9,joint = Transpose[transfer[a[[i]]]].joint], {i,7,9}];
tail[l_] := With[{h=Accumulate[prefix[l]]}, Table[If[i>j,0,h[[j-i+1]]],{i,d+1},{j,d+1}]];
maps = Total[tail[Drop[a,8]] * (joint.tail[Drop[b,9]])];
h = Take[ListConvolve[Table[(-1)^j Binomial[n+1,j],{j,0,d}],maps,{1,-1},0],d+1];
If[First[h]=!=1 || Reverse[h]=!=h,Print["palindrome failure"];Exit[1]];
f = FromDigits[Reverse[h],x];
gap = (f D[f,{x,2}]-D[f,x]^2)/.x->-4600;
If[!TrueQ[gap>0],Print["Laguerre failure"];Exit[1]];

Export["ferroni.wl",ToString/@h,"Lines"];
(* R < S < A < V in label order. Split at the final R and the first A.
   The i letters from S and j from V between the cuts can be chosen
   independently. Insert the S letters in decreasing order, followed by
   the V letters in increasing order. Include the first A as a sentinel.
   A new minimum preserves a descent at the start or after a descent.
   A new maximum preserves it only at a descent, or at an allowed end.
   Insertion position count is slots. k+same positions preserve k descents. *)
insert[v_,slots_,same_] := With[{keep = Range[0,Length[v]-1]+same},
     Append[v keep,0]+Prepend[v (slots-keep),0]];
(* Before last R, after first A, and the S subword of the middle, respectively. *)
block[m_,same_] := FoldList[insert[#1,#2,same]&, {1},Range[m,m+62]];
(* Pack coefficients at a base exceeding 158!, so multiplying is exact convolution. *)
base=2^1024;
pack[v_] := FromDigits[Reverse[v],base];
left=pack/@block[16,0]; right=pack/@block[16,1]; mid=block[1,1];
ans=0;
Do[
  v=mid[[i+1]];
  Do[
   ans+=Binomial[63,i] Binomial[63,j] left[[64-i]] right[[64-j]] pack[v];
   v=insert[v,i+j+1,0],
   {j,0,63}],{i,0,63}];
w=Reverse[IntegerDigits[ans,base]];
If[Length[w]=!=127 || First[w]=!=1,Print["degree failure"];Exit[1]];
fail[m_] := Select[Range[125],Function[j,
 w[[j+1]]^2 j (m-j) < w[[j]] w[[j+2]] (j+1)(m-j+1)]];
If[fail[126] =!= {125} || fail[127] =!= {}, Exit[1]];
Export["ulc.wl",ToString/@w,"Lines"];
(* Enumerate onto maps directly and remove the package's extra power of t. *)
PacletDirectoryLoad[Environment["SYMCAT_PACKAGES"]];
Needs["PosetData`"];
small[name_, size_, covers_] := Module[{t, poset, onto, wpoly},
  poset = Poset[size, covers];
  wpoly = Cancel[PEulerianPolynomial[poset,t]/t];
  onto[k_] := Count[Tuples[Range[k],size], f_ /;
    Length[Union[f]] == k && AllTrue[covers, f[[First[#]]] <= f[[Last[#]]] &]];
  <|"id" -> name, "input" -> {size,covers},
    "values" -> <|"W" -> CoefficientList[wpoly,t], "E" -> Table[onto[k],{k,0,size}]|>|>
];
cases = {
  small["parallel2", 2, {}], small["series2", 2, {{1,2}}],
  small["parallel4", 4, {{1,3},{2,3}}],
  small["series4", 4, {{1,3},{2,3},{3,4}}],
  <|"id" -> "graded","input" -> {n,-4600},"values" -> <|"violates" -> (gap>0)|>|>,
  <|"id" -> "unweighted","input" -> {16,63},"values" -> <|
    "degree" -> Length[w]-1,"top" -> (ToString /@ Take[Reverse[w],3])|>|>
};
If[Export["wolfram.json", <|"version" -> $Version, "cases" -> cases|>, "RawJSON"] === $Failed, Exit[1]];
Exit[0];

'use strict';
const V={spans:[[0,1],[1,2],[2,3],[3,5]],menu:[[0,1],[2,3],[0,2],[1,3]]};
const U={spans:[[0,1],[1,2],[2,4],[4,5]],menu:[[0,1],[2,3],[1,2],[0,3]]};
const key=x=>x.join(':');
function fits(M){const rows=[];function f(i,used,seq){if(i===M.menu.length){rows.push(seq);return;}for(const j of M.menu[i])if(!used.has(j))f(i+1,new Set([...used,j]),[...seq,j]);}f(0,new Set(),[]);return rows;}
const shared=V.spans.flatMap((s,i)=>{const j=U.spans.findIndex(t=>key(s)===key(t));return j<0?[]:[[i,j]];});
const F=fits(V), G=fits(U);
const tup=(rows,side)=>rows.map(r=>shared.map(ij=>r[ij[side]])).sort();
const T=[tup(F,0),tup(G,1)];
const opts=shared.map((_,i)=>[...new Set(T[0].map(t=>t[i]).filter(j=>T[1].some(t=>t[i]===j)))].sort());
const localBound=Math.max(...opts[0].flatMap(a=>opts[1].map(b=>new Set([a,b]).size)));
const pairCounts=T[0].flatMap(a=>T[1].map(b=>a.filter((v,i)=>v===b[i]).length));
const opt=Math.max(...pairCounts);
if(localBound!==2||opt!==1||F.length!==2||G.length!==2)throw Error('wrong counterexample');
const exactKeyOriginsChanged=V.spans.filter(([s,e])=>U.spans.some(([a,b])=>a===s&&b!==e)).map(s=>s);
console.log(JSON.stringify({inventedOnly:true,fixedFaceRows:5,spansPerPartition:[4,4],maxMatched:[4,4],unchangedSpans:shared.length,oldStartsRetainedButRightEndChanged:exactKeyOriginsChanged.length,possibleSharedTuples:T,individualCommonOpts:opts,intersectionMatchingUpper:localBound,jointMaximumRetained:opt,forcedChangeCountAmongUnchanged:shared.length-opt,historicalAssignmentOrReadingVerified:false}));

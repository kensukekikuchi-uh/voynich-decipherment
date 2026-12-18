'use strict';
// Artificial symbol IDs, unrelated to any manuscripts, same role for all edges.
const edges=[[0,1],[2,3],[4,3],[4,5],[6,7],[8,9],[10,11]];
function map(es){
 const e=new Map();
 for(const [x,y] of es) e.set(x,(e.get(x)||[]).concat(y));
 return x=>e.get(x)?.length===1?e.get(x)[0]:x;
}
const F=map(edges),G=map(edges.map(([x,y])=>[y,x]));
const f=x=>G(F(x))===x?F(x):x, g=x=>F(G(x))===x?G(x):x;
const diffs=[...[...Array(6)].map(()=>[0,1]),...[...Array(4)].map(()=>[2,3]),[2,12],[2,12],...[...Array(5)].map(()=>[13,12])];
const ls=[...Array(13).fill(7),...Array(26).fill(6),...Array(9).fill(7),...Array(3).fill(6)];
function check(h,v){
 const samples=[];let i=0,j=0;
 for(const [wi,n] of ls.entries())for(let p=0;p<n;p++){
  const interior=p>0&&p<n-1;let x=14,y=14;
  if(wi>=39&&(p===1||(wi<44&&p===2))) [x,y]=diffs[i++];
  else if(interior){
   if(j<138)x=y=j<h?0:2;
   else if(j<197)x=y=j-138<v?1:5;
   j++;
  }
  samples.push([x,y,interior]);
 }
 if(i!==17||j<197)throw Error('bad artificial cohort');
 function stats(left,right){
  let H=[0,0,0],V=[0,0,0];
  for(const [x,y,interior] of samples){
   const l=interior?left(x):x,r=interior?right(y):y;
   if(x===y){H[1]+=l!==y;V[1]+=r!==x;}
   else {H[0]+=l===y;V[0]+=r===x;}
   H[2]+=l!==y;V[2]+=r!==x;
  }
  return [H,V];
 }
 const old=stats(F,G),gate=stats(f,g);
 if(JSON.stringify(old)!=='[[10,138,145],[6,59,70]]'||JSON.stringify(gate)!==JSON.stringify([[6,h,11+h],[6,v,11+v]]))throw Error('bad rates');
 return [old,gate];
}
let cells=0;
for(let h=0;h<=138;h++)for(let v=0;v<=59;v++){
 check(h,v);cells++;
}
const out={
 C1374:{fixedNonidentityGate:'keep only reciprocal unique edges at the same role',bothDirectionsCorrections:6},
 C1375:{oldIdentityErrors:17,oldErrors:[145,70],gatedErrorsBound:[[11,149],[11,70]],gatedNewDamage:[[0,138],[0,59]]},
 C1376:{strictWinAgainstBaselineWhenRetainedDamageAtMost:5,tieWhenRetainedDamage:6,HMinusVResidualBounds:[-59,138]},
 C1377:{roleInvariantArtificialWords:ls.length,artificialSlots:ls.reduce((a,b)=>a+b,0),originalDifferentWords:ls.length-39,artificialSlotsInOriginallyDifferentWords:ls.slice(39).reduce((a,b)=>a+b,0),artificialTrainingEdgeCount:edges.length,realizableDamagePairsInConstruction:cells},
 C1378:{bothDamageRemoved:check(0,0)[1],noneRemoved:check(138,59)[1],HOnlyDamageRemoved:check(0,59)[1],VOnlyDamageRemoved:check(138,0)[1]},
 C1379:{observedGatedDamage:null,fullWordsCorrect:null,independentlyVerifiedReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

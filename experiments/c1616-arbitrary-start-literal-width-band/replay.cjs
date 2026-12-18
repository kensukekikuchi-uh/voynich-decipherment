'use strict';
// New anonymous length-band arithmetic, no historical input.
function assess(){
 const L=[29,24,10],M=[3,5,3],U=[1,1,2],A=[26,19,7];
 const sum=x=>x.reduce((a,b)=>a+b,0),O=['123','132','213','231','312','321'];
 function mask(order,lo,hi){
  const z=[0,0,0];let p=0;
  for(const q of order){const i=Number(q)-1;z[i]=Math.max(0,Math.min(p+L[i]-1,hi)-Math.max(p,lo)+1);p+=L[i];}
  const pureMin=z.map((x,j)=>Math.max(0,x-M[j]-U[j]));
  const pureMax=z.map((x,j)=>Math.min(x,A[j]));
  return {z,pureMin,pureMax,admissible:sum(pureMin)<=8&&sum(pureMax)>=8};
 }
 const profiles=[];
 for(const edge of ['prefix','suffix'])for(const order of O){
   const good=[];
   for(let K=8;K<=23;K++){
    const row=edge==='prefix'?mask(order,0,K-1):mask(order,63-K,62);
    if(row.admissible)good.push([K,row.z,row.pureMin,row.pureMax]);
   }
   const j=edge==='prefix'?order[0]:order[2],next=edge==='prefix'?order[1]:order[1];
   const min3=Math.min(...good.map(g=>Math.max(g[2][2],8-g[3][0]-g[3][1])));
   const max3=Math.max(...good.map(g=>Math.min(g[3][2],8-g[2][0]-g[2][1])));
   profiles.push({edge,order,edgePanel:j,nearPanel:next,Kbounds:[good[0][0],good.at(-1)[0]],pureFiveR3Bounds:[min3,max3]});
 }
 const binary=[];
 for(const order of O){
   const allowed=[];const byR3=new Set();
   for(let s=0;s<=24;s++){
    const t=mask(order,16-s,31-s);if(!t.admissible)continue;allowed.push(s);
    const a=Math.max(t.pureMin[2],8-t.pureMax[0]-t.pureMax[1]);
    const b=Math.min(t.pureMax[2],8-t.pureMin[0]-t.pureMin[1]);
    for(let i=a;i<=b;i++)byR3.add(i);
   }
   binary.push({order,allowed,possibleR3PureFive:[...byR3].sort((a,b)=>a-b)});
 }
 return {minimumWidthBandLength:162,runLength:63,coarseKbounds:[8,23],sharpProjectedKbounds:[Math.min(...profiles.map(x=>x.Kbounds[0])),Math.max(...profiles.map(x=>x.Kbounds[1]))],nonbinary:profiles,binary,binaryStartsSomeOrder:[...new Set(binary.flatMap(x=>x.allowed))].sort((a,b)=>a-b),actualStartOrFullWidthVectorObserved:false};
}
console.log(JSON.stringify(assess()));

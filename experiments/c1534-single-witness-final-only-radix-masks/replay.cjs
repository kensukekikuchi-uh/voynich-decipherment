'use strict';
// New arithmetic on hypothetical relative indices; no historical inputs.
function hOnly(){
 const orders=['123','132','213','231','312','321'], L=[29,24,10],b=22, n=63;
 const all=[], marg=[];
 for(const o of orders) {
  const idx=Array.from({length:b},()=>[[],[],[]]);const g=Array.from({length:b},()=>[]);
  const start=[];let k=0;
  for(const ch of o){const j=Number(ch)-1;start[j]=k;for(let u=0;u<L[j];u++){idx[k%b][j].push(u);g[k%b].push(k);k++;}}
  const P=idx.flatMap((v,i)=>v.map(a=>a.length).join('')==='110'?[i]:[]);
  const T=idx.flatMap((v,i)=>v.map(a=>a.length).join('')==='111'?[i]:[]);
  const masks=[], projections=[],count={};let allStarts=0, Yregion=[0,0], allowedByStart=new Array(b*b-n+1).fill(0);
  for(const t of T)for(const y of [...P,t]){
    const B=[...P,t],miss=new Set(B.flatMap(q=>g[q]));
    const yR1=start[0]+idx[y][0][0];miss.delete(yR1);
    const sig=[0,1,2].map(j=> Array.from({length:L[j]},(_,z)=>z).filter(z=>miss.has(start[j]+z)).join(','));
    masks.push(sig.join('|'));projections.push(sig.slice(1).join('|'));
    Yregion[Number(y===t)]++;
    let local=0;
    for(let s=0;s<=b*b-n;s++){
       let okay=true;
       for(let k=0;k<n;k++) if(!miss.has(k)&&Math.floor((s+k)/b)===(s+y)%b){okay=false;break;}
       if(okay){ local++; allStarts++; ++allowedByStart[s]; }
    }
    count[local]=(count[local]||0)+1;
  }
  const A=[...new Set(masks)].sort(),M=[...new Set(projections)].sort();
  const R2=[...new Set(M.map(x=>x.split('|')[0]))].sort(); all.push({A,M,R2});
  marg.push({order:o,choices:masks.length,distinctMasks:A.length,distinctR2R3Projections:M.length,
    yOnTwoOrThreeOccurrenceClass:Yregion,absoluteStartsAndCases:allStarts,
    startsByCase:count,eligibleByStartExtrema:[Math.min(...allowedByStart),Math.max(...allowedByStart)],
    startExcludedForAll:allowedByStart.filter(n=>n===0).length});
 }
 const intersections=(key)=>all.map(x=>all.map(y=>x[key].filter(t=>y[key].includes(t)).length));
 return {rows:marg, intersections:intersections('A'),r2r3Intersections:intersections('M'),r2Intersections:intersections('R2'),
  unionMasks:new Set(all.flatMap(x=>x.A)).size,unionR2R3:new Set(all.flatMap(x=>x.M)).size};
}
console.log(JSON.stringify({result:hOnly(),observedMissingSitePatterns:0}));

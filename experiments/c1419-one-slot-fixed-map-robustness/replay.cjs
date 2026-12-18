'use strict';
const range=n=>Array.from({length:n},(_,i)=>i);
function maps(m,k){
 const out=[];function go(xs,seen){if(xs.length===m){out.push(xs);return;}for(const y of range(k))if(!seen.has(y))go([...xs,y],new Set([...seen,y]));}go([],new Set());return out;
}
function words(n,k){if(n===0)return [[]];return words(n-1,k).flatMap(v=>range(k).map(i=>[...v,i]));}
function cost(s,y,f){
 let lost=0;
 for(const [i,w] of s.entries()){
  const bag=w.map(x=>f[x]); const z=y[i];
  for(const t of range(3))lost+=Math.max(0,bag.filter(x=>x===t).length-z.filter(x=>x===t).length);
 }
 return lost;
}
const keys=maps(3,3);let q=0;
for(const s of words(4,3))for(const y of words(4,3)){
 const tgt=range(3).map(t=>[y[0],t,y[2],y[3]]), M=[];
 for(const f of keys){
  const d=tgt.map(t=>cost([s.slice(0,2),s.slice(2)],[t.slice(0,2),t.slice(2)],f));
  if(Math.max(...d)-Math.min(...d)>1)throw Error('not within one');
  M.push(d);
 }
 const indiv=tgt.map((_,j)=>Math.min(...M.map(d=>d[j])));
 const joint=Math.min(...M.map(d=>Math.max(...d)));
 const best=Math.min(...indiv), worst=Math.max(...indiv);
 if(worst>joint||joint>best+1)throw Error('minmax out of bounds');
 q++;
}
function minmaxBounds(low,high){return [high,low+1];}
const coreA=[0,1,2,3,4,5], coreB=[3,4,5,6,7,8], coreL=[0,1,2];
const shared=(sets)=>new Set(sets.flat()).size;
const out={
 C1419:{scope:'one fixed word alignment and source, one target symbol slot varied, common padded target alphabet',lipschitz:1,syntheticFamilies:q},
 C1420:{pooledPerCaseCosts:[0,1],fixedReversedPerCaseCosts:[1,2],singleFitMinimaxPooled:minmaxBounds(0,1),singleFitMinimaxReversed:minmaxBounds(1,2),oneExactFitForTwoDistinctSlotValuesAtPooledLevel:false},
 C1421:{oldSyntheticControls:[{count:18,bounds:minmaxBounds(1,2)},{count:81,bounds:minmaxBounds(2,3)},{count:129,bounds:[3,4]}]},
 C1422:{fixedBoundaryDeletionMaskForSevenPooledFeasibleCasesMarginBounds:[6,9],artificialUpperSetWitness:[shared([coreA,coreA,coreL]),shared([coreA,coreB,coreL])],sameKeyRequiredAcrossTheseMaskCases:false},
 C1423:{neededToTestMinimalCommonMask:'equality of the two unique minimal six-deletion masks; then feasibility of that mask in each of the other five cases',actualArchivedMaskOverlapKnown:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

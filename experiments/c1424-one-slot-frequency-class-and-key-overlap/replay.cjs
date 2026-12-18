'use strict';
const range=n=>Array.from({length:n},(_,i)=>i);
function badThenAdded(source,target,t,block){
 const d=(src,tgt)=>{let n=0;for(const a of range(4))n+=Math.max(0,src.filter(x=>x===a).length-tgt.filter(x=>x===a).length);return n;};
 let old=source.reduce((n,s,i)=>n+d(s,target[i]),0);
 const deficit=source[block].filter(x=>x===t).length-target[block].filter(x=>x===t).length;
 return [old,old-+(deficit>0)];
}
function retainedPattern(base,i,block){
 return JSON.stringify(base.map((r,j)=>r.map((n,l)=>n+ +(j===i&&l===block)).join(',')).sort());
}
let v=0,e=0;
const vs=range(9).map(j=>[Math.floor(j/3),j%3]);
for(const x of vs)for(const y of vs)for(const z of vs){
 const p=[x,y,z];
 for(const b of [0,1]){
   if((retainedPattern(p,0,b)===retainedPattern(p,1,b))!==(JSON.stringify(x)===JSON.stringify(y)))throw Error('histogram equivalence');
   v++;
 }
}
function canv(n,k){if(n===0)return [[]];return canv(n-1,k).flatMap(r=>range(k).map(x=>[...r,x]));}
const inj=canv(3,4).filter(r=>new Set(r).size===r.length);
for(const src of canv(4,3))for(const tgt of canv(3,3)){
 const used=new Set(tgt),u=range(4).find(t=>!used.has(t)),cases=[...used,u];if(cases.length<3)continue;
 let minmax=Infinity,best=Infinity;
 for(const f of inj){
  const s=[src.slice(0,2).map(x=>f[x]),src.slice(2).map(x=>f[x])],t=[tgt.slice(0,1),tgt.slice(1)];
  const costs=cases.map(j=>badThenAdded(s,t,j,0));
  if(costs.filter(([a,b])=>b<a).length>costs[0][0])throw Error('too many helpful slot values');
  minmax=Math.min(minmax,Math.max(...costs.map(x=>x[1])));best=Math.min(best,...costs.map(x=>x[1]));
 }
 if((minmax<=1)!==(best===0))throw Error('fixed mask max one equivalence');e++;
}
const out={
 C1424:{candidateValues:15,observedTargetClassesBeforeSlot:14,pooledCompatibleCandidateValues:7,compatibleAreOneBaselineFrequencyClass:true,previouslyUnseenCandidateCanPassPooled:false,sourceActiveClassCountInPrintedSample:14},
 C1425:{baselineTargetLength:35,frequencyOfCompatibleClassBounds:[1,4],possiblePooledFrequencyCompletions:[[1,4],[2,3],[3,2],[4,1]]},
 C1426:{oneHoleBaseMinMismatchPooled:1,oneHoleBaseMinMismatchReversedBlocks:2,possibleHelpfulValuesAtBase2AtMost:2},
 C1427:{oldBestCaseRawKeyIncidences:8*3+12*2+48,distinctOldBestKeyUnionBounds:[48,96],allOldBestKeysAlsoOptimalInHarderCasesUnderCommonPaddedAlphabet:9,rawHardIntersectionBounds:[(96-48)/2,48]},
 C1428:{commonMinimumSixDeletionTest:'the seven pooled-compatible labels have identical base frequency vectors in the unique optimal six-deletion mask of one of the two cases requiring six deletions',artificialHistogramChecks:v},
 C1429:{exactSomeCaseIsEquivalentToOneFixedKeyWorstCaseAtMostOne:true,minBoundaryDeletionsForThatProperty:3,artificialMaskRuleChecks:e},
 C1430:{actualFrequencyClassValue:null,actualMaskUnknown:true,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

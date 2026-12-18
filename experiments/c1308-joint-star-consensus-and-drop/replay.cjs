'use strict';
const x={pairs:{"f68r1":{"sites":[29,25,0,1,0],"pairs":[73,63,0,10],"dottedPairs":[0,0,0]},"f68r2":{"sites":[24,18,0,2,0],"pairs":[108,78,0,30],"dottedPairs":[0,0,0]},"f68r3":{"sites":[10,7,0,4,2],"pairs":[19,10,0,9],"dottedPairs":[0,0,4]}},originalOccupancy:{"f68r1":[1,3,1,24,0],"f68r2":[0,6,0,0,18],"f68r3":[1,2,1,6,0]},priorVectors:[[0,5,4],[1,4,4],[1,5,3],[2,3,4],[2,4,3],[2,5,2],[3,2,4],[3,3,3],[3,4,2],[3,5,1],[4,1,4],[4,2,3],[4,3,2],[4,4,1],[4,5,0]]};
function rows(k){
 const labels=[];
 function gen(A){
  if(A.length===k){labels.push(A);return}
  const next=A.length?1+Math.max(...A):0;
  for(let i=0;i<=next;i++)gen([...A,i]);
 }
 gen([]);
 const choices=new Map(), edges=k===2?[[0,1,1]]:[[0,1,0],[0,2,1],[1,2,2]];
 for(const a of labels)for(let s=0;s<1<<k;s++){
  const isMulti=a.map((_,i)=>s>>i&1);
  let dotted=0,pair=[0,0,0],valid=true;
  for(const [i,j,e] of edges){
   const d=+(a[i]!==a[j]);pair[e]=d;
   if(isMulti[i]||isMulti[j]){dotted++;if(!d)valid=false;}
  }
  if(!valid)continue;
  const C=pair.reduce((n,v)=>n+v,0),m=+(Math.max(...a.map(v=>a.filter(x=>x===v).length))*2<=k);
  const v=[...pair,dotted,+!!s,+!!C,m,+(k===3&&C===3),+(k===2&&C===1),+(k===2&&!!s)];
  choices.set(v.join(),v);
 }
 return [...choices.values()];
}
function profiles(K,C,M,dotted){
 let states=new Map([['0',Array(10).fill(0)]]);
 for(const k of K){
  const next=new Map();
  for(const u of states.values())for(const v of rows(k)){
   const w=u.map((n,j)=>n+v[j]);
   if(w[0]+w[1]+w[2]>C||w[3]>dotted||w[4]>M)continue;
   next.set(w.join(),w);
  }
  states=next;
 }
 return [...states.values()].filter(q=>q[0]+q[1]+q[2]===C&&q[3]===dotted&&q[4]===M);
}
const r1=profiles([2,...Array(24).fill(3)],x.pairs.f68r1.pairs[3],0,0);
const r3=profiles([2,...Array(6).fill(3)],x.pairs.f68r3.pairs[3],2,4);
function unique(A){return [...new Set(A.map(z=>z.join()))].sort().map(s=>s.split(',').map(Number));}
function shape(A,C){
 const rows=unique(A.map(r=>[r[5],r[6],r[8]]));
 if(rows.some(([D,M,d2])=>2*D+M-2*d2!==C))throw Error('site-pair identity');
 return rows;
}
const v1=shape(r1,10),v3=shape(r3,9),pv=unique(r3.map(r=>r.slice(0,3)));
if(JSON.stringify(pv)!==JSON.stringify(x.priorVectors)||JSON.stringify(v3)!=='[[3,3,0],[4,1,0],[4,3,1],[5,1,1]]')throw Error('linked r3 profiles');
const byVector=pv.map(t=>{
 const A=r3.filter(r=>t.every((a,j)=>a===r[j]));
 return {pairCounts:t,profiles:unique(A.map(r=>[r[5],r[6],r[8]])),possiblePairOnlyFlags:[...new Set(A.map(r=>r[8]))].sort()};
});
const retainedLoss=unique(r3.map(r=>[r[1]-r[6],r[2]-r[7],r[0]-r[7]]));
if(r3.some(r=>(r[1]-r[6])+(r[2]-r[7])+(r[0]-r[7])!==2*(r[5]-r[6])))throw Error('loss total relation');
if(JSON.stringify(unique(r3.filter(r=>r[1]===5).map(r=>[r[5],r[6],r[8]])))!=='[[5,1,1]]'||JSON.stringify(unique(r3.filter(r=>r[9]).map(r=>[r[5],r[6],r[8]])))!=='[[4,3,1]]')throw Error('conditional joint checks');
const fuller=unique(r3.map(r=>[r[1]-r[6],r[2]-r[7]+1-r[8],r[0]-r[7]+1-r[8]]));
const range=(A,j)=>[Math.min(...A.map(r=>r[j])),Math.max(...A.map(r=>r[j]))];
const out={
 C1308:{knownRRestrictedOccupancy:x.originalOccupancy,oldAllPanelsAffectedBoundsRetained:[12,20],pairOnlyFormula:'different pairs = 2*D + M - 2*d2'},
 C1309:{r1AndR3JointD_M_d2:[v1,v3],r3NoStrictMajorityCounts:[1,3]},
 C1310:{oldR3PairVectorCountReproduced:pv.length,ifHVCount5PairOnlyMustDisagree:byVector.filter(x=>x.pairCounts[1]===5).every(x=>x.possiblePairOnlyFlags.join()==='1'),ifHVCount5OnlyJointProfile:[5,1,1],numberOtherVectorsAllowingBothPairOnlyFlags:byVector.filter(x=>x.possiblePairOnlyFlags.length===2).length},
 C1311:{jointProfileConditionedOnAnonymousPairVector:byVector,equalTripletVectorAllowsAllFourProfiles:true,actualPairVectorNotObserved:true},
 C1312:{retainedComparableSitesAfterRemovingU_H_V:[7,6,6],strictMajorityLossesOnRetainedCohortBoundsU_H_V:[0,1,2].map(j=>range(retainedLoss,j)),sumAcrossThreeDeletionsOnRetainedCohort:"2*(D-M)"},
 C1313:{fullTotalChangeIncludingDroppedMajoritySiteBoundsU_H_V:[0,1,2].map(j=>range(fuller,j)),droppedPairOnlySiteDifferentFromChangedMajority:true},
 C1314:{onePairOnlyDisagreementBitWouldInformJointProfile:true,actualBitUnknown:true,ifPairOnlySiteHasMultiwordThenJointProfile:[4,3,1],pairOnlyMultiwordStatusUnobserved:true},
 C1315:{originalDataRead:false,oldReplayExecuted:false,physicalOrSemanticReadingVerified:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

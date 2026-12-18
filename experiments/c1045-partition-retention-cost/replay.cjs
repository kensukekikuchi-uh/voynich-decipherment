'use strict';
const fixes=[{"edition":"ZL","V":{"matches":330,"starts":126},"U":{"matches":330,"starts":168}},{"edition":"IT","V":{"matches":329,"starts":113},"U":{"matches":330,"starts":128}},{"edition":"RF","V":{"matches":330,"starts":129},"U":{"matches":330,"starts":139}}];
const spec={rowsAreFixedWithinEdition:true,faceCount:23,intervals:330,denominatorSharedStarts:276,referenceIndexes:359};
function intervals(s){return s.slice(0,-1).map((v,i)=>[v,s[i+1]].join(':'))}
function smallPartitions(){
 const N=10,R=[0,2,5,8];let checked=0;
 function count(S,T){return S.filter(s=>T.includes(s)).length}
 for(let m=0;m<1<<(N-1);m++)for(let j=0;j<1<<(N-1);j++){
  const start=z=>[0,...Array.from({length:N-1},(_,i)=>i+1).filter(i=>z&(1<<(i-1)))];
  const A=start(m),B=start(j),d=count(B,R)-count(A,R);
  if(A.length!==B.length||d<=0)continue;
  const a=A.length-count(A,B),left=intervals([...A,N]),right=intervals([...B,N]);
  const lost=left.length-count(left,right), gained=right.length-count(left,right);
  if(a<d||lost<d+1||gained<d+1)throw Error('artificial interval lower');
  checked++;
 }
 return checked;
}
function maximum(adj,restrict=adj.map((_,i)=>i),rightCount=adj.length){
 const owner=Array(rightCount).fill(-1);
 function aug(i, seen){
  for(const j of adj[i]){
   if(seen[j])continue;seen[j]=true;
   if(owner[j]<0||aug(owner[j],seen)){owner[j]=i;return true}
  }
  return false;
 }
 let m=0;
 for(const i of restrict)if(aug(i,[]))m++;
 return {m,owner};
}
function reachesUnknown(adj,owner,marked){
 const match=new Map(owner.flatMap((i,j)=>i===-1?[]:[[i,j]]));
 const todo=[adj.findIndex((_,i)=>!match.has(i))];const seen=new Set();
 while(todo.length){const i=todo.pop();if(seen.has(i))continue;seen.add(i);
  if(marked.includes(i))return true;
  for(const j of adj[i])if(j!==match.get(i)&&owner[j]>=0)todo.push(owner[j]);
 }
 return false;
}
let graphs=0;
const M=3,full=[0,1,2];
for(let bits=0;bits<1<<(M*M);bits++){
 const V=full.map(i=>full.filter(j=>bits&(1<<(M*i+j))));
 const v=maximum(V);
 if(v.m!==M-1)continue;
 for(let b=0;b<1<<M;b++){
  const flag=full.filter(i=>b&(1<<i)), known=full.filter(i=>!(b&(1<<i)));
  const U=V.map((a,i)=>flag.includes(i)?full:a);
  const fullMax=maximum(U).m, knownMax=maximum(V,known).m;
  if(fullMax!==knownMax+flag.length||(fullMax===M)!==reachesUnknown(V,v.owner,flag))throw Error('artificial augmentation');
  graphs++;
 }
}
const toy=[[0],[0],[0,1]], toyU=[[0],[0],[0,1,2,3]];
const syntheticCounterexample={unknownIntervalCount:1,minimumKnownDeficiency:2-maximum(toy,[0,1],4).m,VM:maximum(toy,undefined,4).m,UM:maximum(toyU,undefined,4).m};
if(syntheticCounterexample.VM!==2||syntheticCounterexample.UM!==2||syntheticCounterexample.minimumKnownDeficiency!==1)throw Error("synthetic counterexample");
const alternating={old:[0,2,4,6,8],fresh:[0,1,3,5,7],end:9};
const altOld=intervals([...alternating.old,alternating.end]),altNew=intervals([...alternating.fresh,alternating.end]);
if(altOld.some(a=>altNew.includes(a)))throw Error("synthetic alternating marker");
const profile=fixes.map(e=>{
 const d=e.U.starts-e.V.starts;const n=spec.intervals;
 return {edition:e.edition,oldRetained:e.V.starts,newRetained:e.U.starts,minimumStartsAddedAndAlsoRemoved:d,minimumStartSymmetricDifference:2*d,
 oldAndNewDistinctIntervalsEachAtLeast:d+1,atMostExactIntervalOverlap:n-d-1,minimumAssignedIntervalIndexPairsLost:d+1-(n-e.V.matches),
 minimumAssignedIntervalIndexPairsGained:d+1-(n-e.U.matches),cardinalityOnlyVToUSamePartitionGuaranteed:e.V.matches===e.U.matches};
});
const output={
 C1045:{scope:spec,margins:fixes,requiresSameOrderedRowsAndEndsWithinEdition:true,upperSharedRetentionForVMaxComparedToAttainedUSharedRetention:true},
 C1046:{profile,changedStartNotRemovedRow:true,minimumDistinctIntervalBoundForEachSideAddedOnePerAffectedCommonBoundaryBlock:true,syntheticIntervalCases:smallPartitions(),oneSyntheticChangedBlockWithFourPrivateStartsPerSide:{nonsharedIntervalsPerSide:altOld.length,maxIntervalLength:2}},
 C1047:{variantVAssignmentsAreEligibleInUOnTheSamePartition:true,maximumMatchAloneCannotForcePartitionChangeIn:['ZL','RF'],possibleITReassignmentOnFixedOldPartitionScored:false},
 C1048:{ifRUnknownIntervalsAreUniversalThenNewMaximum:'old matching maximum restricted to the other intervals, plus R',ITKnownOnlyUnmatchedRange:[0,1],samePartitionPossibleIffAllKnownOnlyMatch:true,syntheticCounterexample},
 C1049:{ITAlternateCriterion:'from the single unmatched interval a V alternating path reaches a universalized interval',unknownIntervalsAloneAreNotSufficient:true,syntheticGraphsChecked:graphs,actualITReachabilityKnown:false},
 C1050:{existenceOfOldOptimalSolutionsNotNewReadings:true,physicalBoundaryKnown:false,sourceDataRead:false,independentlyVerifiedReadings:0}
};
process.stdout.write(JSON.stringify(output)+'\n');

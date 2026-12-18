'use strict';
const x=[{"pairCounts":[0,5,4],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[1,4,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[1,5,3],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[2,3,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[2,4,3],"profiles":[[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[2,5,2],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[3,2,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,3,3],"profiles":[[3,3,0],[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,4,2],"profiles":[[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,5,1],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[4,1,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,2,3],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,3,2],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,4,1],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,5,0],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]}];
function range(a){return [Math.min(...a),Math.max(...a)];}
function gcd(a,b){return b?gcd(b,a%b):a;}
function rat(n,d){const q=gcd(n,d);return [n/q,d/q];}
const den=[7,6,6];
const P=x.map(({pairCounts:[hu,hv,uv],profiles})=>({vec:[hu,hv,uv],counts:[7-hv,6-uv,6-hu],profiles}));
if(P.length!==15||P.some(q=>q.counts.reduce((a,b)=>a+b,0)!==10))throw Error('fixed total');
const extrema=[0,1,2].map(j=>range(P.map(x=>x.counts[j])));
const maxKeep=P.map(x=>Math.max(...x.counts));
const chooseMax=q=>{
 let j=0;
 for(let i=1;i<3;i++)if(q.counts[i]*den[j]>q.counts[j]*den[i])j=i;
 return rat(q.counts[j],den[j]);
};
const bestRates=P.map(chooseMax).sort((a,b)=>a[0]*b[1]-a[1]*b[0]);
const signatures=new Set(P.map(q=>q.counts.join()));
if(!['6,2,2','2,6,2','2,2,6'].every(z=>signatures.has(z)))throw Error('adverse rows');
const inc=[new Set(),new Set(),new Set()];
let notes=0;
for(const q of P)for(const [D,M,d2] of q.profiles){
 notes++;const J=7-M;
 if(J!==4&&J!==6)throw Error('old majority count');
 for(let j=0;j<3;j++){
  const N=q.counts[j],delta=7*N-J*den[j];
  if(j===0&&delta>0)throw Error('U improvement impossible');
  if(j>0){
   const L=J-(1-d2)-N;
   if(L<0||delta!==J-7*(1-d2+L)||((delta>0)!==(d2===1&&L===0))||delta===0)throw Error('retained site algebra');
  }
  if(delta>0)inc[j].add(rat(delta,7*den[j]).join());
 }
}
if(inc[0].size||[...inc[1]].sort().join(';')!=='1,7;2,21'||[...inc[2]].sort().join(';')!=='1,7;2,21')throw Error('sharp anonymous rate endpoints');
const out={
 C1316:{dropOrder:['U','H','V'],retainedComparableDenominators:den,possiblePostDropMajorityCountBoundsByDrop:extrema,worstFixedDropCounts:[2,2,2],worstFixedDropRates:[[2,7],[1,3],[1,3]]},
 C1317:{eachDropCanUniquelyMaximizeCount:true,noFixedDropDominates:true,alreadyRegisteredComparableCountIsDifferentFromMajorityCount:true},
 C1318:{postHocBestPossibleCountBounds:range(maxKeep),postHocBestPossibleRateBounds:[bestRates[0],bestRates.at(-1)],legitimatePreselectionNotEstablished:true},
 C1319:{minimaxRandomizedExpectedCount:{choiceWeights:[1,1,1],weightTotal:3,value:[10,3]},minimaxRandomizedExpectedRate:{choiceWeights:den,weightTotal:19,value:[10,19]},notAProbabilityDistributionOverActualHistoricalStates:true},
 C1320:{pairedProfilesInAbstractEnumeration:notes,UDeletionCannotRaiseDisplayedMajorityRate:true,HVDeletionRaisesRateOnlyIfPairOnlySitePreviouslyDisputedAndRetainedLossZero:true},
 C1321:{possiblePositiveRateGainsHOrV:[[2,21],[1,7]],rateGainDoesNotCreateAnyNewStrictMajority:true},
 C1322:{actualOutcomeVectorUnobserved:true,notARecommendationToDiscardWitnesses:true},
 C1323:{physicalReadingEstablished:false,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

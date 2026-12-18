'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==4)throw Error('pass archive C267–268 output and method');
const archived=JSON.parse(process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('frozen source mismatch');return b.toString('utf8')})[0]);
const n=archived.common,t=archived.both;
const q=archived.posthocLeafDiagnostic;
if(n!==90||t!==4||q.distinctPositiveFolioNumbers!==3||q.excludedDueToOppositeSide!==1||q.remainingDistinctFolioNumbers!==2)
 throw Error('different earlier finite coverage scope');
const F=[1n];for(let i=1;i<=n;i++)F[i]=F[i-1]*BigInt(i);
const C=(n,k)=>k<0||k>n?0n:F[n]/(F[k]*F[n-k]);
function folds(amt,g,s,k){
 const totalPositive=g.reduce((a,b)=>a+b,0), d=C(amt,s);
 function f(i,used,hit,w){
  if(i===g.length)return hit>=k?w*C(amt-totalPositive,s-used):0n;
  let x=0n;for(let j=0;j<=g[i];j++)x+=f(i+1,used+j,hit+(j>0?1:0),w*C(g[i],j));
  return x;
 }
 return [f(0,0,0,1n),d];
}
function summarize(amt,weights,thresholds){
 return thresholds.map(k=>{
  const test=(s)=>folds(amt,weights,s,k), prob8=test(8);
  return {differentPositiveFolioGroupsNeeded:k,
    probabilityAtEightDrawsRoundedMillionths:Number((prob8[0]*1000000n+prob8[1]/2n)/prob8[1]),
    drawsForAtLeastPercent:[50,80,95].map(p=>{
     for(let i=0;i<=amt;i++){const [l,d]=test(i);if(l*100n>=BigInt(p)*d)return [p,i]}
     return [p,null];
    })};
 });
}
const C650={populationCommonEligibleIndexedPositions:n,positivePositions:t,associatedFolioGroupSizes:[2,1,1],
 shapeHitDoesNotCertifyATrueName:true,trialCountsWereCalculatedNotSampled:true,summaries:summarize(n,[2,1,1],[1,2,3])};
const C651={samePositionsButIgnoringFolioGroupingByTreatingEachPositivePositionAsDistinct:
 summarize(n,[1,1,1,1],[2,3]), thisIsASyntheticIndependenceProxyNotADifferentObservedManuscript:true};
const C652={onlyTheSingleKnownOppositeFacePositivePositionExcludedHypothetically:true,population:n-1,
 remainingPositiveGroups:[2,1],summaries:summarize(n-1,[2,1],[1,2,3]),
 removingAnEntirePreviouslyExposedFolioOrSamplingFolioGroupsInsteadIsUnassessed:true};
console.log(JSON.stringify({C650,C651,C652,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

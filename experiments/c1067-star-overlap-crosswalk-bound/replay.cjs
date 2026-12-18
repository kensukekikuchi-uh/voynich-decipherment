'use strict';
const z={"numbers":{"f68r1":{"sites":29,"comparable":25,"pairs":73,"difference":10,"compMulti":0,"kMax":3,"siteOccupancyByAdmittedWitnessCount":[1,3,1,24,0],"bounds":{"anyLetterDisagreement":[4,5],"noStrictMajority":[0,4],"strictMajoritySurvivesAnyOneDeletion":[19,21],"allFourAdmitted":[0,0]}},"f68r2":{"sites":24,"comparable":18,"pairs":108,"difference":30,"compMulti":0,"kMax":4,"siteOccupancyByAdmittedWitnessCount":[0,6,0,0,18],"bounds":{"anyLetterDisagreement":[5,10],"noStrictMajority":[0,7],"strictMajoritySurvivesAnyOneDeletion":[11,18],"allFourAdmitted":[18,18]}},"f68r3":{"sites":10,"comparable":7,"pairs":19,"difference":9,"compMulti":2,"kMax":3,"siteOccupancyByAdmittedWitnessCount":[1,2,1,6,0],"bounds":{"anyLetterDisagreement":[3,5],"noStrictMajority":[1,3],"strictMajoritySurvivesAnyOneDeletion":[2,3],"allFourAdmitted":[0,0]}}},"any":{"sites":63,"comparable":50,"differingPairs":49,"pairs":200,"withFewerThanTwoAdmitted":13},"possibleR1Pairs":["HU","HV","UV"],"r3DifferentHV":[1,2,3,4,5],"uniqueTypesByHV":[58,55],"uniqueUnionFromOldREADME":77,"uniqueVWholeLabelsOutsideGroup":52};
const N=z.any.pairs,D=z.any.differingPairs;
const distinctShared=z.uniqueTypesByHV[0]+z.uniqueTypesByHV[1]-z.uniqueUnionFromOldREADME;
function* partitions(n,p=[0]){
 if(p.length===n){yield p;return}
 const cap=Math.max(...p)+1;
 for(let k=0;k<=cap;k++)yield*partitions(n,[...p,k]);
}
function pairMismatches(p){
 let d=0;for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++)d+=Number(p[i]!==p[j]);return d;
}
function possibilities(n,groupSize,max){
 const atoms=[...partitions(groupSize)].map(p=>[pairMismatches(p),Number(p[0]!==p.at(-1))]);
 let states=new Set(['0:0']);
 for(let i=0;i<n;i++){
  const next=new Set();
  for(const key of states){
   const [all,hv]=key.split(':').map(Number);
   for(const [a,b] of atoms)if(all+a<=max)next.add((all+a)+':'+(hv+b));
  }
  states=next;
 }
 return [...states].map(x=>x.split(':').map(Number));
}
const r1=z.numbers.f68r1,r2=z.numbers.f68r2;
const R1=possibilities(r1.siteOccupancyByAdmittedWitnessCount[3],3,r1.difference);
const R2=[...new Set(possibilities(r2.siteOccupancyByAdmittedWitnessCount[4],4,r2.difference).filter(([x])=>x===r2.difference).map(([,x])=>x))].sort((a,b)=>a-b);
const pre=[];
for(const pair of z.possibleR1Pairs){
 const direct=pair==='HV';
 const first=[...new Set(R1.filter(([x])=>r1.difference-x===0||r1.difference-x===1).map(([x,y])=>y+Number(direct)*(r1.difference-x)))];
 const count=r1.siteOccupancyByAdmittedWitnessCount[3]+Number(direct)+r2.comparable+z.numbers.f68r3.comparable;
 for(const a of first)for(const b of R2)for(const c of z.r3DifferentHV)pre.push({count,pair,disagreements:a+b+c,ds:[a,b,c]});
}
const possible=pre.filter(x=>x.count-x.disagreements<=distinctShared);
const endpoints=x=>[Math.min(...x),Math.max(...x)];
function rat(num,den){const g=(a,b)=>b?g(b,a%b):a;const c=g(num,den);return [num/c,den/c]}
const grid=[49,50].map(count=>{
 const p=possible.filter(x=>x.count===count);
 const d=endpoints(p.map(x=>x.disagreements));
 const minGap=rat(d[0]*N-D*count,count*(N-count));
 return {HVEligiblePairs:count,HVExactDifferent:d,HVExactSame:endpoints(p.map(x=>x.count-x.disagreements)),panelR2HVDifferences:endpoints(p.map(x=>x.ds[1])),minRateGapAgainstOtherPairs:minGap};
});
const out={
 C1067:{sharedTypeCount:distinctShared,wordCountsHV:z.uniqueTypesByHV,union:z.uniqueUnionFromOldREADME,VFullStarLabelsAllDistinct:z.uniqueVWholeLabelsOutsideGroup,anySameNumberCompleteAgreementInPairsInvolvingAMultiwordLabel:false},
 C1068:{HVComparablePairCountPossible:[49,50],HVExactSameWholeLabelMustBeDistinctSharedType:true,HVExactSameNumberPossible:endpoints(possible.map(x=>x.count-x.disagreements)),sharedTypesWithoutRecordedSameNumberCompleteMatchPossible:endpoints(possible.map(x=>distinctShared-(x.count-x.disagreements))),notAnUpperBoundOnNumberOfWrongLocationQueries:true},
 C1069:{panelHVMismatchesBeforeSharedTypeCap:[0,1,2].map(i=>endpoints(pre.map(x=>x.ds[i]))),panelHVMismatchesAfterCap:[0,1,2].map(i=>endpoints(possible.map(x=>x.ds[i]))),anonymousCountConfigurationsAfterCap:possible.length,allocationNotObserved:true},
 C1070:{conditionalMargins:grid,totalPairs:N,totalDifferent:D,pooledOtherPairRateStrictlyLowerThanHV:true,notIndependentTrialsOrVersionAccuracy:true},
 C1071:{actualSetsOrWordIDsRecovered:false,referenceMeaningKnown:false,independentlyVerifiedReadings:0,originalInputsRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

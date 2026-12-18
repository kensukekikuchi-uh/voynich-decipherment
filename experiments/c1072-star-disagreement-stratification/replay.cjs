'use strict';
const panelTotals=[[73,10],[108,30],[19,9]];
const prev=[{"HVEligiblePairs":49,"HVExactDifferent":[13,20],"HVExactSame":[29,36],"panelR2HVDifferences":[3,10],"minRateGapAgainstOtherPairs":[199,7399]},{"HVEligiblePairs":50,"HVExactDifferent":[14,20],"HVExactSame":[30,36],"panelR2HVDifferences":[4,10],"minRateGapAgainstOtherPairs":[7,150]}];
const individual=[[0,5],[0,10],[1,5]];
function gcd(a,b){if(b===0n)return a<0n?-a:a;return gcd(b,a%b)}
function rat(a,b){a=BigInt(a);b=BigInt(b);if(b<0n){a=-a;b=-b}const g=gcd(a,b);return [a/g,b/g]}
const cmp=(a,b)=>a[0]*b[1]-b[0]*a[1];
const sum=(a,b)=>rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
const mul=(a,b)=>rat(a[0]*b[0],a[1]*b[1]);
const enc=x=>x.map(Number);
const z=rat(0,1);
const mk=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
const cases=prev.map(({HVEligiblePairs:n,HVExactDifferent:[globalMin,globalMax]})=>{
 const denom=[n-25,18,7];
 const comp=(h,i)=>{
  const [N,D]=panelTotals[i],m=denom[i];
  return rat(h*N-D*m,m*(N-m));
 };
 const noneAboveMaximum=panelTotals.map(([N,D],i)=>Math.floor(D*denom[i]/N));
 const ad=[];
 for(const a of mk(...individual[0]))for(const b of mk(...individual[1]))for(const c of mk(...individual[2])){
  const v=[a,b,c],k=a+b+c;
  if(k<globalMin||k>globalMax)continue;
  const diffs=v.map(comp);
  const maximum=diffs.reduce((a,b)=>cmp(a,b)>0n?a:b);
  const totalWeight=diffs.reduce((r,g,i)=>sum(r,mul(g,rat(panelTotals[i][0],200))),z);
  const equalWeight=diffs.reduce((r,g)=>sum(r,mul(g,rat(1,3))),z);
  const pos=diffs.map((d,i)=>cmp(d,z)>0n?i+1:null).filter(Boolean);
  ad.push({maximum,totalWeight,equalWeight,pos,v});
 }
 function best(k,rank){return ad.reduce((a,b)=>rank*Number(cmp(a[k],b[k]))<=0?a:b)}
 function report(k,rank){const x=best(k,rank);return {gap:enc(x[k]),anonymousDifferences:x.v}}
 return {HVPairs:n,denom,noneAboveMaximum,largestPanelGapMin:report('maximum',1),
 commonPanelSizeWeightsMin:report('totalWeight',1),equalPanelWeightsRange:[report('equalWeight',1),report('equalWeight',-1)],
 possiblePositivePanelSets:[...new Set(ad.map(x=>x.pos.join(''))) ].sort().map(w=>[...w].map(Number))};
});
const out={
 C1072:{samePanelsAndWitnessPairCohort:true,panelTotals,comparisonGroupSecondIsPooledOtherWitnessPairsWithinEachPanel:true,allPanelsNonpositiveWouldAllowAtMostDifferent:11,minimumHVDifferentFromJointMarginsByDenominator:[13,14]},
 C1073:{cases,anyPositivePanelNecessary:true,whichActualPanelsPositiveKnown:false},
 C1074:{commonPanelSizeWeightingRetainsPositiveContrast:true,equalPanelWeightsNeedNot:true,noClaimForArbitraryWeights:true},
 C1075:{countsNotIndependentTrials:true,physicalOrWitnessAccuracyUnknown:true,independentlyVerifiedReadings:0,sourceFree:true}
};
process.stdout.write(JSON.stringify(out)+'\n');

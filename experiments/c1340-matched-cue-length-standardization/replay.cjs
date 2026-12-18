'use strict';
const x={"strict":{"sameH":{"P":{"by":{"4":[1,0,0,0],"5":[5,4,3,0],"6":[2,1,1,0],"7":[1,1,1,0],"8":[3,2,1,0],"10":[1,1,1,0]},"totalCue":9},"S":{"by":{"4":[4,0,0,0],"5":[4,0,0,0],"6":[6,1,0,0],"7":[5,4,1,0],"8":[5,3,0,0],"9":[1,1,0,0],"10":[1,0,0,0]},"totalCue":9},"pairs":{"distinctP":13,"distinctS":26,"sharedTypesExcluded":1,"eligiblePWithCue":9,"eligibleSWithCue":9,"matchedLengths":3,"pairs":11,"outcomes":[1,7,0,3],"byLength":{"6":[0,1,0,0],"7":[1,3,0,0],"8":[0,3,0,3]},"status":"descriptive"}},"agreement":{"P":{"by":{"4":[1,0,0,0],"5":[2,1,1,0],"6":[1,1,1,0],"7":[1,1,1,0],"8":[1,1,0,0]},"totalCue":4},"S":{"by":{"4":[4,0,0,0],"5":[3,0,0,0],"6":[5,1,0,0],"7":[2,2,0,0],"8":[4,2,0,0],"9":[1,1,0,0]},"totalCue":6},"pairs":{"distinctP":6,"distinctS":19,"sharedTypesExcluded":1,"eligiblePWithCue":4,"eligibleSWithCue":6,"matchedLengths":3,"pairs":5,"outcomes":[0,3,0,2],"byLength":{"6":[0,1,0,0],"7":[0,2,0,0],"8":[0,0,0,2]},"status":"descriptive"}}},"bang":{"sameH":{"P":{"by":{"4":[1,0,0,0],"5":[5,4,3,0],"6":[2,1,1,0],"7":[1,1,1,0],"8":[3,2,1,0],"10":[1,1,1,0],"11":[1,1,1,0]},"totalCue":10},"S":{"by":{"4":[4,0,0,0],"5":[4,0,0,0],"6":[8,1,0,0],"7":[6,4,1,0],"8":[5,3,0,0],"9":[1,1,0,0],"10":[1,0,0,0]},"totalCue":9},"pairs":{"distinctP":14,"distinctS":29,"sharedTypesExcluded":1,"eligiblePWithCue":10,"eligibleSWithCue":9,"matchedLengths":3,"pairs":11,"outcomes":[1,7,0,3],"byLength":{"6":[0,1,0,0],"7":[1,3,0,0],"8":[0,3,0,3]},"status":"descriptive"}},"agreement":{"P":{"by":{"4":[1,0,0,0],"5":[2,1,1,0],"6":[1,1,1,0],"7":[1,1,1,0],"8":[1,1,0,0]},"totalCue":4},"S":{"by":{"4":[4,0,0,0],"5":[3,0,0,0],"6":[6,1,0,0],"7":[2,2,0,0],"8":[4,2,0,0],"9":[1,1,0,0]},"totalCue":6},"pairs":{"distinctP":6,"distinctS":20,"sharedTypesExcluded":1,"eligiblePWithCue":4,"eligibleSWithCue":6,"matchedLengths":3,"pairs":5,"outcomes":[0,3,0,2],"byLength":{"6":[0,1,0,0],"7":[0,2,0,0],"8":[0,0,0,2]},"status":"descriptive"}}}};
const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
function f(n,d){if(!d)throw Error('zero denominator');const g=gcd(n,d);return [n/g,d/g];}
const cmp=(a,b)=>a[0]*b[1]-b[0]*a[1];
const diff=(a,m,b,n)=>f(a*n-b*m,m*n);
const range=A=>{const z=[...A].sort(cmp);return [z[0],z.at(-1)];};
function summarize(R) {
 const shared=Object.keys(R.P.by).filter(k=>Object.hasOwn(R.S.by,k)).map(Number).sort((a,b)=>a-b);
 const pair=Object.entries(R.pairs.byLength).map(([L,[both,p,s,neither]])=>{
  const n=both+p+s+neither;return [+L,f(both+p,n),f(both+s,n),f(p-s,n)];
 });
 const pooled=R.pairs.outcomes, sum=pooled.reduce((a,b)=>a+b,0);
 const deltaPool=f(pooled[1]-pooled[2],sum);
 let num=0,den=1;
 for(const q of pair){const [a,b]=q[3];num=num*b+a*den;den*=b;}
 const equally=f(num,den*pair.length);
 if(R.pairs.sharedTypesExcluded!==1||R.pairs.eligiblePWithCue!==R.P.totalCue||R.pairs.eligibleSWithCue!==R.S.totalCue)throw Error('share gate');
 const candidate=shared.filter(k=>R.P.by[k][0]>R.P.by[k][1]&&R.S.by[k][0]>R.S.by[k][1]);
 const allTypeOld=shared.map(L=>{
  const p=R.P.by[L],s=R.S.by[L];return [L,diff(p[2],p[0],s[2],s[0])];
 });
 const allRemainingAfterShared=Object.fromEntries(candidate.map(K=>[K,shared.flatMap(L=>{
  const p=R.P.by[L],s=R.S.by[L];const sub=+(K===L);
  return p[0]===sub||s[0]===sub?[]:[[L,diff(p[2],p[0]-sub,s[2],s[0]-sub)]];
 })]));
 if(pair.some(q=>q[3][0]<0)||allTypeOld.some(q=>q[1][0]<0)||Object.values(allRemainingAfterShared).some(row=>row.some(q=>q[1][0]<0)))throw Error('matched dominance');
 const cueRateP=Object.values(R.P.by).filter(q=>q[1]>0).map(q=>f(q[2],q[1]));
 const cueRateS=Object.values(R.S.by).filter(q=>q[1]>0).map(q=>f(q[2],q[1]));
 const lr=range(cueRateP)[0],ur=range(cueRateS)[1];
 const scope=[R.P,R.S].map(role=>pair.reduce((n,[L])=>n+role.by[L][1],0));
 return {pair,deltaPool,equally,separateWeightsLowerCueBearingGap:diff(lr[0],lr[1],ur[0],ur[1]),cueTypeCountsAtMatchedLengths:scope,commonLengthConditionalGapRange:range(pair.map(q=>q[3])),allTypeOld,candidateSharedNoCueRemovedLength:candidate,allRemainingAfterShared};
}
const all=Object.fromEntries(Object.entries(x).map(([policy,C])=>[policy,Object.fromEntries(Object.entries(C).map(([role,R])=>[role,summarize(R)]))]));
const H=all.strict.sameH,C=all.strict.agreement;
if(H.pair.map(t=>t[3].join('/')).join()!=='1/1,3/4,1/2'||C.pair.map(t=>t[3].join('/')).join()!=='1/1,1/1,0/1'||JSON.stringify(all.bang.sameH.pair)!==JSON.stringify(H.pair)||JSON.stringify(all.bang.agreement.pair)!==JSON.stringify(C.pair)||H.candidateSharedNoCueRemovedLength.join()!=='4,5,6,8'||C.candidateSharedNoCueRemovedLength.join()!=='4,5')throw Error('archived marginal ratios');
const out={
 C1340:{pairOutcomeOrder:['bothInitial','POnlyInitial','SOnlyInitial','neitherInitial'],countsAreFullCartesianProductsNotIndependentTrials:true},
 C1341:{strictHByLengthConditionalPairs:H.pair,strictAgreementByLengthConditionalPairs:C.pair,bangCountsAgree:true},
 C1342:{sameH:{equalLengthWeightDifference:H.equally,pairWeightedDifference:H.deltaPool,commonLengthWeightDifferenceRange:H.commonLengthConditionalGapRange},agreement:{equalLengthWeightDifference:C.equally,pairWeightedDifference:C.deltaPool,commonLengthWeightDifferenceRange:C.commonLengthConditionalGapRange}},
 C1343:{differenceNonnegativeForAnySameLengthWeights:true,allTypeSeparateWeightsCanReverseSameH:true,separateCueBearingWeightGapLowerSameH:H.separateWeightsLowerCueBearingGap,separateCueBearingWeightGapLowerAgreement:C.separateWeightsLowerCueBearingGap},
 C1344:{allNovelTypesStrictDifferencesByLength:{sameH:H.allTypeOld,agreement:C.allTypeOld},supportedSharedLengthsDoNotChangeWithPadding:true},
 C1345:{removedSharedTypeCueFree:true,possibleAnonymousRemovedLengthsStrict:{sameH:H.candidateSharedNoCueRemovedLength,agreement:C.candidateSharedNoCueRemovedLength},nonnegativeWhenStillComparableAfterAnyDeletionCompatibleWithMargins:true,sameExcludedSpellingAcrossTheTwoScopesWithinPolicy:true,jointCandidateSharedLengthsStrict:[4,5],strictCueBearingTypeCountsAtMatchedLengths:{sameH:H.cueTypeCountsAtMatchedLengths,agreement:C.cueTypeCountsAtMatchedLengths},trueSharedLengthUnknown:true},
 C1346:{historicalRolesNotPhysicallyVerified:true,conditionalOnCuePresenceNotRecurrenceIndependence:true},
 C1347:{independentManuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

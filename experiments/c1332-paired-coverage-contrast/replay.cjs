'use strict';
const a={"H":[17,28,0,98],"C":[15,20,0,91]};
const b={"same":[5,0,0,15],"different":[1,1,0,2]};
const covered=x=>x[0]+x[1];
const sum=x=>x.reduce((a,b)=>a+b,0);
const kept=b.same.map((v,i)=>v+b.different[i]);
const N=sum(kept), mH=kept[0]+kept[1], mC=kept[0]+kept[2];
const total={H:[covered(a.H),sum(a.H)],C:[covered(a.C),sum(a.C)]};
const outside={H:[total.H[0]-mH,total.H[1]-N],C:[total.C[0]-mC,total.C[1]-N]};
const omitted=outside.H[1]-outside.C[1],h=[Math.max(0,outside.H[0]-omitted),Math.min(outside.H[0],outside.C[1])],signed=h.map(n=>n-outside.C[0]);
const M=[];
for(let c=h[0];c<=h[1];c++){
 const MAX=Math.min(c+outside.C[0],2*outside.C[1]-c-outside.C[0]);
 const MIN=Math.abs(c-outside.C[0]);
 for(let d=MIN;d<=MAX;d+=2)M.push(d+kept[1]+kept[2]);
}
const abs=[Math.min(...M),Math.max(...M)];
if(N!==24||mH!==7||mC!==6||signed.join()!=='-8,9'||abs.join()!=='1,68')throw Error('scope counts');
const out={
 C1332:{sameHistoricalRowPinAndUnitInventoryPin:true,sameInteriorOccurrenceAdmission:true,uniqueAnchoredCentersAreDistinctOccurrencesInEachWitness:true,physicalIdentityIndependentlyVerified:false},
 C1333:{matchedAnchors:N,unchangedSpellingAnchors:sum(b.same),changedSpellingAnchors:sum(b.different),matchedCoveredH_C:[mH,mC],matchedAsymmetricStatusCountsH_C:kept.slice(1,3)},
 C1334:{total,unpairedByThisMatchingRule:outside,fullRawCountDifference:total.H[0]-total.C[0],pairedCountDifference:mH-mC,unmatchedMarginalCountDifference:outside.H[0]-outside.C[0]},
 C1335:{matchedCoveredH_CIfOnlyObservedAsymmetricAnchorExcluded:[mH-1,mC],matchedCountAfterSuchHypotheticalExclusion:N-1,optionalEEMultiplicityCannotChangeThatBinaryContrast:true},
 C1336:{assumedOneToOnePairingNotObserved:true,additionalCAnchorsInHypotheticalPairing:outside.C[1],necessarilyUnusedHOccurrences:omitted,possibleCoveredHAmongThosePairs:h,signedAdditionalPairedDifference:signed,combinedSignedPairedDifferenceBounds:signed.map(x=>x+mH-mC)},
 C1337:{hypotheticalTotalPairs:outside.C[1]+N,possibleCoverageStatusDisagreementCountBounds:abs,endpointsCardinalityRelaxationOnly:true},
 C1338:{requiresIndependentPhysicalCrosswalkAndEqualScoringEligibility:true,noNewActualPositionAdjudicated:true},
 C1339:{independentManuscriptReadings:0,oldReplayExecuted:false,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

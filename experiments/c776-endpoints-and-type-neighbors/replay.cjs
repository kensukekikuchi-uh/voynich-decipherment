'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["5166b22d762b8685de5906c825eff2c1a0e7d1e30616b328735048a75f13bbd8","2f95c2528d35f9990193d04b2c963dc1ccae0fbf753d0587071a7734b4601d8d","9f5211f868312d8608b1fb839aef7b789a3f2fd74ddb0d72efb9514e0e6a861e"];
if(process.argv.length!==5)throw Error('pass three pinned archive files');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===1?t:JSON.parse(t);});
function run(A,M,B){
const q=A.c343.queries.one,c=A.c343.ordinaryControls.one,s=A.c344.one,n=B.C757.fixedOldEligibleOrdinaryRowWordPairsPerFiveCharacterLabel;
if(q.join()!=='4,4,0,0,236,0,0'||c.join()!=='236,204,172'||s.singleton.join()!=='64,48'||s.anchor.join()!=='1,12,12'||s.overlap.join()!=='0,0'||n!==59||!M.includes("x[0]+x.at(-1)")||!M.includes("if(i===j)continue;const d=delta(a,b)"))throw Error('unexpected matched endpoint scope');
const factor=4,ordinary=c.map(x=>x/factor);
const single=s.singleton.map(x=>x/factor),repeat=[n-single[0],ordinary[1]-single[1]],anchor=s.anchor.slice(1),other=[n-anchor[0],ordinary[1]-anchor[1]],outsideRepeat=[repeat[0]-anchor[0],repeat[1]-anchor[1]],repeatNeg=repeat[0]-repeat[1];
if(ordinary[0]!==n||repeatNeg!==4||outsideRepeat.join()!=='31,27')throw Error('unbalanced archived table');
const cases=[{noRepeatNear:0,minRepeat:1+repeatNeg},{noRepeatNear:1,minRepeat:3},{noRepeatNear:2,minRepeat:4}],rMax=Math.floor(anchor[0]/2)+Math.floor(outsideRepeat[0]/2),noN=single[0]-single[1];
const bounds=cases.map(x=>({...x,totalDistinctTypeCountLower:single[0]+x.minRepeat,typeNearRateLower:[single[0]+x.minRepeat-noN-x.noRepeatNear,single[0]+x.minRepeat]}));
const lo=bounds.reduce((a,b)=>a.typeNearRateLower[0]*b.typeNearRateLower[1]<b.typeNearRateLower[0]*a.typeNearRateLower[1]?a:b).typeNearRateLower,hi=[single[0]+rMax-noN,single[0]+rMax];
return {C776:{sameStrictLengthFiveRowWordUnitsPerLabel:n,oneOfFourHasAnyCandidatePreservingBothEndpoints:true,atLeastTwoOfThreeLaterLabelsHaveNoSuchCandidate:true,matchedSourceEndpointPairDistinctFromTheOtherThreeSourceEndpointPairs:true,actualWhichLabelHasCandidatesUnknown:true},
C777:{endpointCompatibleTargetRecordsAcrossOriginalFourEndpointPairs:anchor[0],endpointCompatibleTargetRecordsWithExactCopyAtAnotherPNumber:anchor[0],endpointCompatibleDistinctTargetSpellingCountUpper:Math.floor(anchor[0]/2),fixedMiddleCharacterDifferencesForEverySuchCandidate:[2,3],oneCompatibleLabelPotentialMinMiddleChanges:[2,3],otherThreeHaveNoEndpointPreservingOpportunity:true},
C778:{ordinaryLengthFiveRecordCounts:{unit:'numbered P row and normalized word',all:[n,ordinary[1]],singleton:single,repeated:repeat,oneSourceEndpointPair:anchor,allOtherEndpoints:other,repeatedOutsideAnchor:outsideRepeat},pairedValuesAreNumberOfRecordsAndNumberWithAnOtherRowDistanceOneNeighbor:true,comparatorsNotIndependentGenuineLabelTruth:true},
C779:{distinctOrdinaryTypesRangeFromMargins:[Math.min(...bounds.map(x=>x.totalDistinctTypeCountLower)),single[0]+rMax],typeHasNeighborIfAnyOfItsOldOccurrencesHasAnOtherRowNeighbor:true,repeatTypeWithAnyNeighborMayMissItInAtMostOneOfItsOccurrenceRows:true,atMostRepeatTypesWithNoEligibleNeighbor:Math.floor(repeatNeg/2)},
C780:{typeNeighborRateBounds:[lo,hi],casewiseLowerBounds:bounds,coarseConservativeNotSharpClaim:true,actualDistinctTypeRateNotMeasured:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function old(file,expected){
 const s=fs.readFileSync(file);
 if(hash(s)!==expected)throw Error('unexpected aggregate');
 return JSON.parse(String(s));
}
if(process.argv.length!==7)throw Error('five fixed anonymous predecessor snapshots required');
const fig=old(process.argv[2],'593b81da53bdce62ee531032e4e15191811088a8dda0dafadea88c9cf611687b');
const ord=old(process.argv[3],'a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14');
const center=old(process.argv[4],'95c6ec593ff85a88860a4445440a396ef677e760870d58edb4b6dc731907f0f3');
const short=old(process.argv[5],'ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab');
const length=old(process.argv[6],'6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4');
const N=46,s=str=>fig.c368.strata[str+':figure:-:11'];
const [h,v]=['H','V'].map(w=>fig.c370.witnesses[w].exposure['2']);
const tagType=fig.c369.classSupportHistogram[0],u=Object.values(tagType).reduce((a,b)=>a+b,0);
if(!same(s('H'),[17,17])||!same(s('V'),[17,17])||u!==17||
 !same(h,[17,17])||!same(v,[16,16])||!same(fig.c370.shared,[2,1,0,1,0]))throw Error('marker gate');
const both=v[0],cq=[2,3,4,10],ns=cq.map(n=>ord.c341[n]['H>V'].denominators[1]),
 centerCount=center.c366.train[3],overlap=(a,b)=>[Math.max(0,a+b-N),Math.min(a,b)];
if(!same(ns,[44,31,22,1])||centerCount!==38)throw Error('ordinary gate');
const C796={commonNumberedPUniverseCondition:N,sameFragmentContinuesInBoth:u,
 eachWitnessHasAnAdmittedCrossMarkerTwoWordWindow:[h[0],v[0]],
 commonCrossMarkerOpportunityNumbers:both,
 ordinaryBothNumbersByLengths:Object.fromEntries(cq.map((n,i)=>[n,ns[i]])),
 commonCrossMarkerNumbersAlsoWithOrdinaryBothByLengths:Object.fromEntries(cq.map((n,i)=>[n,overlap(both,ns[i])])),
 commonCrossMarkerNumbersAlsoWithOldAnchoredOrdinaryCenters:overlap(both,centerCount),
 anchoredCenterNumbersOutsideStrictOrdinaryThreeWordCommonCohortAtLeast:centerCount-ns[1],
 actualCoLocatedSpellingOrPhysicalBoundaryNotScored:true};
const l=length.C750;
if(!same(l.fourSingleWordLengths,[5,5,5,5])||!same(l.fourMultiWordComponentLengthMultiset,[3,4,4,6])||
 !l.earlierCohortAuditKeepsSameSixSharedNumberAndSpellingPairsUnderTheComparedNormalizations||
 short.c379.commonLabels!==6||short.c379.one.L[0][0]!==4||short.c379.multi.L[0][0]!==4)
 throw Error('common label length gate');
const totals=[...new Set(l.fourMultiWordComponentLengthMultiset.flatMap((x,i)=>
 l.fourMultiWordComponentLengthMultiset.slice(i+1).map(y=>x+y)))].sort((a,b)=>a-b);
const own=['H','V'].map(w=>fig.c370.witnesses[w].stats);
if(own.some(x=>!same(x,[3,2,0,3,0]))||fig.c370.shared[3]!==1)throw Error('pure length coverage gate');
const C797={eachWitnessOwnMultiwordLengthCompatibleDistinctNumbers:[3,3],
 amongSixteenNeitherWitnessHasAnyOwnMultiwordLengthCompatibleQuery:[both-(3+3-1),both-3],
 joinedLengthConsequenceConditionalOnSameFixedSharedLCohort:true,
 sharedCrossingNumberTuplesWithOneOfTwoCompleteMultiwordLLengthVectors:fig.c370.shared[3],
 joinedLengthOfThatKnownOpportunity:totals,targetShortWordLengths:l.fourSingleWordLengths,
 cannotReachFiveByAtMostOneSingleCharacterEditAtThatNumber:true,
 numbersStillPotentiallyEligibleForFiveCharacterJoinedCandidateAtMost:both-1,
 actualJoinedFiveCharacterCandidatesOrLMatchesUnknown:true};
const H=ord.c341[2]['H>V'].denominators[0],V=ord.c341[2]['V>H'].denominators[0],
 current=ns[0];
if(H!==44||V!==45||H!==current||h[0]!==v[0]+1)throw Error('mixed windows gate');
// a and b denote the two numbered seats outside the H ordinary cohort.
// The V ordinary cohort contains a but not b. A seat has status 0=neither
// crossing witness, 1=H-only crossing, 2=both crossing.
const outcome=new Set();
for(let a=0;a<3;a++)for(let b=0;b<3;b++){
 if(a===1&&b===1)continue; // exactly one H-only crossing seat in the whole system
 outcome.add([+(a===2)+ +(b===2),+(a>=1)+ +(b===2)].join(','));
}
const C798={alreadyOrdinaryBoth:current,
 sameWitnessOrdinaryAndCrossingIntersection:{H:overlap(H,h[0]),V:overlap(V,v[0])},
 totalBothNumberGateWhenEachWitnessMayUseEitherMode:[44,46],
 possibleAddedNumbersPairSameModeCrossingOrMixedModes:[...outcome].map(x=>x.split(',').map(Number)).sort((a,b)=>a[0]-b[0]||a[1]-b[1]),
 extraMixedOnlyJointNumbersAtMost:1,
 actualCommonCutOrNewCrossWindowContentNotScored:true};
for(const x of [{C796},{C797},{C798,originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0}])
 console.log(JSON.stringify(x));

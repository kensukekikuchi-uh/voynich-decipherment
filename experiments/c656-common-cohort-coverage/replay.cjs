'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==4)throw Error('pass old C267–268 aggregate and method');
const a=JSON.parse(process.argv.slice(2).map((q,i)=>{const b=fs.readFileSync(q);if(sha(b)!==pins[i])throw Error('prior archive drift');return b.toString('utf8')})[0]);
const v=a.versions,n=a.common, k=a.hist[3], bits=[1,2,4], pairs=[3,5,6];
const ed=['ZL','IT','RF'], total=v.map(i=>i.hist[1]+i.hist[2]), micro=[];
if(String(a.hist)!=='84,1,1,4'||v[0].hist[1]!==k||v[0].hist[2]!==1||a.both!==k)throw Error('different shared cohort');
for(const x of bits)for(const y of pairs){
 const count=bits.map(b=>k+Number((x&b)!==0)+Number((y&b)!==0));
 const missing=count.map((m,i)=>total[i]-m);
 if(missing.some((x,i)=>x<0||x>v[i].eligible-n))continue;
 micro.push({onePositiveEdition:ed[bits.indexOf(x)],twoPositiveEditions:ed.filter((_,i)=>y&bits[i]),
  positivesWithinCommon:count,positivesOutsideCommon:missing});
}
const span=x=>[Math.min(...x),Math.max(...x)];
const C656={sameScopesAndPhysicalTruthNotAssumed:true,commonEligible:n,commonAllThreePositive:k,commonAllThreeSingleDivision:k,
 relaxingIndividuallyUniqueDivisionCriterionDoesNotAddAllThreePositiveHere:true,
 uniqueZLMultipleLocationIsEitherOutsideCommonScopeOrOneOfTwoPartiallyPositiveCountCases:true};
const C657={anonymousCompatibleOneAndTwoPositiveMembershipAssignments:micro,
 oldAllEligiblePositiveTotals:total,
 commonEligiblePositiveBounds:ed.map((_,i)=>span(micro.map(x=>x.positivesWithinCommon[i]))),
 ITMinusRFPositiveCountBounds:span(micro.map(x=>x.positivesWithinCommon[1]-x.positivesWithinCommon[2])),
 orderCanReverseInThisAnonymousMatchedSubsample:true};
const C658={comparisonUniverseOutsideSharedPositiveBounds:ed.map((_,i)=>span(micro.map(x=>x.positivesOutsideCommon[i]))),
 sumOfITAndRFOutsideSharedPositiveCounts:span(micro.map(x=>x.positivesOutsideCommon[1]+x.positivesOutsideCommon[2])),
 groupIdentityPhysicalPlacementAndMeaningNotDetermined:true};
console.log(JSON.stringify({C656,C657,C658,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

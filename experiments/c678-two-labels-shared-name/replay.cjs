'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0","813845e88226fcc857e80697fb4af939e4b31321daa15e1edbee92c7f47d4b0f"];
if(process.argv.length!==4)throw Error('pass C243–246 archive output/method');
const v=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('old direct-anchor archive differs');return b.toString('utf8')});
const d=v[0].trim().split('\n').map(JSON.parse), C678=[], C679=[], C680=[];
function fixture(n,sameLabel){
 // Anonymous generalized tokens, not real words. Both role labels stay outside the body.
 const B=Array.from({length:n},(_,i)=>i+2), a=0, b=sameLabel?0:1;
 return {firstHits:B.filter(x=>x===a).length,secondHits:B.filter(x=>x===b).length,sourceEquality:a===b,U:B.length};
}
for(const [ed,,dir] of d){
 const [a,b]=dir, n=a[1];
 if(a[0]!==true||b[0]!==true||a[2]!==0||b[2]!==0||b[1]!==n||n<1)throw Error('different archived direct comparison');
 const yes=fixture(n,true), no=fixture(n,false);
 if(yes.firstHits||no.secondHits||!yes.sourceEquality||no.sourceEquality)throw Error('bad synthetic alternative');
 C678.push({edition:ed,sharedProposedTargetBodyEligibleOccurrences:n,exactHitsOfTheTwoRecordedQueries:[0,0],sourceEqualityNotArchived:true});
 C679.push({edition:ed,orderedTypePairsIfInputsDifferentAtMost:n*(n-1),
  unconstrainedOrderedPairsOfTypesAtMost:n*n,
  distinctJointSingleOutputTypeChoicesIfInputsEqualAtMost:n,
  actualBodyDistinctTypeCountUnknown:true});
 C680.push({edition:ed,anonymousSameInputWithSameZeroSummary:yes,anonymousDifferentInputsWithSameZeroSummary:no});
}
const C681={equalityBeforeOrderedInjectionEquivalentToEqualityAfter:true,
 unorderedCountBagModelPreservesCountBagEqualityInstead:true,
 narrowOneSharedSingleConventionHypothesisWouldFailIfCorrespondingSourceQueriesAreDifferent:true,
 trueBotanicalEntityOrPhysicalLabelUnknown:true,
 futureMinimalAnonymousContrast:['same ordered source token','same source character-count bag','one shared nominated output token type independently known or unassessed']};
console.log(JSON.stringify({C678,C679,C680,C681,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

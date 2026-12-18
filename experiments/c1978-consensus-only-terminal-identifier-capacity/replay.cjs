"use strict";
function run(){
 const alphabet=26,excluded=7,maxEndTypes=alphabet-excluded;
 return {assumptions:{maxEndTypes,frozenStandingCandidateEndExclusions:excluded,asciiTranscript:true,sameOrdinalCodeMustBeInjectiveAtDistinctFixedAddresses:true},
 branches:[24,25].map(k=>{
  const J=k+18+7,all=J-20,only1=k-5;
  return {r1CoAdmitted:k,coAdmittedAcrossPanels:J,minimumExact:all,maxExactWithSharedWordTypeConstraint:36,minimumExactR1:only1,
     pooledMinimumExceptionsForOneGlobalFixedEnding:Math.max(0,all-maxEndTypes),pooledMinimumCollidingPairs:Math.max(0,all-maxEndTypes),
     minimumLabelsParticipatingInAtLeastOnePooledCollision:all-maxEndTypes+1,
     r1MinimumExceptions:Math.max(0,only1-maxEndTypes),ifR1ExactAgreementHasNoEndingReuse:{possibleByCapacity:only1<=maxEndTypes,allAvailableEndTypesUsedIfPossible:only1===maxEndTypes,atLeastOtherExactLabelsCollidingWithR1IfPossible:only1===maxEndTypes?10:null}};
 }),actualEndTallyObserved:false,physicalIdentityOrRanksVerified:false};
}
console.log(JSON.stringify(run()));

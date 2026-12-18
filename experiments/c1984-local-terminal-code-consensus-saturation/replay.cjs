"use strict";
function run(){
 const alphabet=19,pairTotal=10,results=[],zeroFull=[],zeroEnd=[];
 for(const j of [24,25]){
  for(let whole=0;whole<=5;whole++)for(let end=0;end<=whole;end++){
   const fullExc=Math.max(0,j-whole-alphabet),endExc=Math.max(0,j-end-alphabet);
   results.push([j,whole,end,fullExc,endExc]);
   if(!fullExc)zeroFull.push([j,whole,end]);
   if(!endExc)zeroEnd.push([j,whole,end]);
  }
 }
 const hull=k=>[24,25].map(j=>[Math.min(...results.filter(a=>a[0]===j).map(a=>a[k])),Math.max(...results.filter(a=>a[0]===j).map(a=>a[k]))]);
 return {orderOfRows:['coAdmitted','wholeSpellingDisagreements','endingDisagreements','wholeAgreementSubsetExceptionLower','terminalAgreementSubsetExceptionLower'],configuredMargins:results.length,wholeAgreementSubsetZeroExceptionNecessary:zeroFull,terminalAgreementSubsetZeroExceptionNecessary:zeroEnd,withinR1LowerBoundRanges:{wholeAgreementSubset:hull(3),terminalAgreementSubset:hull(4)},onZeroBranch:{discordantTriples:5,pairDisagreementEventsConsumed:5*2,otherDisagreementEvents:pairTotal-5*2},actualEndingDisagreementsObserved:false,physicalRankVerified:false};
}
console.log(JSON.stringify(run()));

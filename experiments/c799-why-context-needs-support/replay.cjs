'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function verify(file,pin){
 const b=fs.readFileSync(file);
 if(crypto.createHash('sha256').update(b).digest('hex')!==pin)throw Error('predecessor SHA-256 mismatch');
 return String(b);
}
if(process.argv.length!==5)throw Error('use the old count output, static method, and earlier joint audit');
const old=JSON.parse(verify(process.argv[2],'95c6ec593ff85a88860a4445440a396ef677e760870d58edb4b6dc731907f0f3'));
verify(process.argv[3],'b580fd8a04ae4c0ad0a968cac664781417fd7cc1824c385a852567001b075c1e');
const joint=Object.assign({},...verify(process.argv[4],'92c040be2cc6af882ad7614c17ec65702ead5ee35c6c8d651b46e1a802dc8031').trim().split('\n').map(JSON.parse));
const ds=old.c367.out['V>H'].diag,N=ds.changed,pinRows=ds.maxDistinctRowSupport,gate=3;
const t=joint.C794.maxDistinctObservedReverseTiedSourceRoleKeys;
if(N!==7||ds.alternatives!==N||pinRows!==1||joint.C792.reverseTiesAmongExposedOriginallyWrong!==4||t!==3)
 throw Error('training count/tie gate');
const C799={fixedOldTrainingNonidentityObservations:N,
 afterAnyRefinementMaxOldRowSupportPerNonidentityAlternative:pinRows,
 oldRulesPassingOriginalDistinctRowSupportGateAfterRefinement:0,
 originalDistinctRowSupportGate:gate,
 minNewDistinctNumberedRowsForPreviouslySeenRefinedAlternative:gate-pinRows,
 minNewDistinctNumberedRowsForPreviouslyUnseenRefinedAlternative:gate,
 anyDeterministicCoarseningOfReverseKeyHasAtLeastOneOldTrainingContradiction:true,
 oldTrainingMismatchesAtLeastByNumberOfHeldExposedTiedKeys:Object.fromEntries(
  Array.from({length:t},(_,i)=>[i+1,i+1])),
 maxPoolsWithDistinctRowSupportAtLeastThreeUnderSourceLetterPreservingCoarsening:Math.floor(N/gate)};
function allowance(total,yes){
 if(total<yes||yes<0||yes>1)throw Error('invalid old refinement scope');
 return Math.max(gate-yes,3*total-4*yes);
}
const known=[],unseen=[];
for(let g=0;g<=516;g++){
 for(const s of [0,1]){
  if(g<s)continue;
  const p=allowance(g,s);
  for(const [k,valid] of [[p,true],[p-1,false]]){
   if((k+s>=3&&4*(s+k)>=3*(g+k))!==valid)throw Error('gate algebra');
  }
  if(g<=6)(s?known:unseen).push([g,p]);
 }
}
const C800={bestCaseAssumesConsistentAddedOccurrencesAndEnoughDistinctNumbers:true,
 examplesOldKeyObservationsAndMinNewSupportingOccurrencesPreviouslySeen:known,
 examplesOldKeyObservationsAndMinNewSupportingOccurrencesPreviouslyUnseen:unseen,
 minimumTotalNewSupportingOccurrencesForBothBranchesAlreadySeenAtOneTiedKey:4,
 minimumDistinctNewNumberedRowsIfBothBranchesCanAppearPerNumber:2,
 observedNewGroundTruthTrainingExamples:0,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C799},{C800}])console.log(JSON.stringify(x));

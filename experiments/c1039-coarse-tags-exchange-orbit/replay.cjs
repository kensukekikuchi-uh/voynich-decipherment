'use strict';
const rows=[{"branch":"V","edition":"ZL","witness":"main","k":837,"matched":330},{"branch":"V","edition":"ZL","witness":"independent","k":515,"matched":330},{"branch":"V","edition":"IT","witness":"main","k":815,"matched":329},{"branch":"V","edition":"IT","witness":"independent","k":501,"matched":329},{"branch":"V","edition":"RF","witness":"main","k":869,"matched":330},{"branch":"V","edition":"RF","witness":"independent","k":505,"matched":330},{"branch":"U","edition":"ZL","witness":"main","k":976,"matched":330},{"branch":"U","edition":"ZL","witness":"independent","k":548,"matched":330},{"branch":"U","edition":"IT","witness":"main","k":879,"matched":330},{"branch":"U","edition":"IT","witness":"independent","k":509,"matched":330},{"branch":"U","edition":"RF","witness":"main","k":885,"matched":330},{"branch":"U","edition":"RF","witness":"independent","k":505,"matched":330}];
const fact=[1n];
for(let i=1;i<=330;i++)fact[i]=fact[i-1]*BigInt(i);
const above=(n,q)=>fact[q]**BigInt(Math.floor(n/q))*fact[n%q];
function maxProfiles(n,q){
 const a=Math.floor(n/q), b=n%q;
 return fact[n]/(fact[a]**BigInt(q-b)*fact[a+1]**BigInt(b));
}
function envelope(n,q,h){
 if(q>=n)return fact[n];
 const m=Math.min(q+h,n);
 return fact[m]*above(n-m,q);
}
function* partitions(n,min=1){
 if(!n){yield [];return}
 for(let i=min;i<=n;i++)for(const tail of partitions(n-i,i))yield [i,...tail];
}
let envelopeChecks=0;
for(let n=1;n<=16;n++)for(let q=2;q<=5;q++){
 const vals=Array(n+1).fill(0n);
 for(const g of partitions(n)){
  const d=g.reduce((a,z)=>a+Math.max(0,z-q),0);
  const prod=g.reduce((a,z)=>a*fact[z],1n);
  if(prod>vals[d])vals[d]=prod;
 }
 let best=0n;
 for(let h=0;h<=n;h++){
  if(vals[h]>best)best=vals[h];
  if(best!==envelope(n,q,h))throw Error('small anonymous envelope check');
  envelopeChecks++;
 }
}
const qList=[2,3,4,5];
const decoded=rows.map(({branch,edition,witness,k,matched:n})=>{
 const goal=1n<<BigInt(k);let minClasses=2;
 while(envelope(n,minClasses,0)<goal)minClasses++;
 const q=qList.map(q=>{
  let exact=0;while(envelope(n,q,exact)<goal)exact++;
  const den=maxProfiles(n,q);
  const coarseLower=(goal+den-1n)/den;
  const logFloor=coarseLower.toString(2).length-1;
  return {q,minRemainingExactIndexAnswers:exact,coarseProfileCountUpperBound:den.toString(),residualOrbitAtLeastPowerOfTwo:Math.max(exact,logFloor)};
 });
 return {branch,edition,witness,k,matched:n,q,minimumDistinctTagsNecessary:minClasses,minimumBitFlagsNecessary:Math.ceil(Math.log2(minClasses))};
});
let residualMinimum=qList.map((q,i)=>Math.min(...decoded.filter(x=>x.witness==='independent').map(x=>x.q[i].minRemainingExactIndexAnswers)));
const binaryIndependent=Math.min(...decoded.filter(x=>x.witness==='independent').map(x=>x.q[0].residualOrbitAtLeastPowerOfTwo));
const output={
 C1039:{oldFixedWitnessCount:rows.length,independentWitnessesNotPooled:true,globalTagHistogramIdenticalAcrossEachOrbit:true,ordinalOrMeaningProved:false},
 C1040:{fullTagProfileAssumedAccurateAndInOrbit:true,residualCount:'product over classes in each exchange group of (class size)!',allAdmissibleProfilesOfOneFixedOrbitEqualFiberSizes:true,exampleGroupSizeFiveTagSizesTwoAndThree:{profiles:Number(fact[5]/fact[2]/fact[3]),remainingPerProfile:Number(fact[2]*fact[3]),remainingExactIndexes:3}},
 C1041:{remainingExactIndexesForKnownTags:'sum within exchange groups of (group size minus number of represented tags)',anonymousBudgetEnvelope:'(q+h)! times the factorial packing of the remaining matched rows with cap q, with q+h capped at n',artificialEnvelopeChecks:envelopeChecks},
 C1042:{cataloguedBranches:decoded,minimumExactIndexAnswersOverSeparateIndependentWitnesses:residualMinimum,independentBinaryCaseAtLeastPowerOfTwo:binaryIndependent},
 C1043:{tagSeparationNecessaryNotSufficient:true,finerOracleOrDifferentPartitionNotAssessed:true},
 C1044:{concreteTagAssignmentsOrIndependentProfilesAvailable:false,manuscriptMeaningsOrIndicesVerified:0,sourceFreeAtRuntime:true}
};
process.stdout.write(JSON.stringify(output)+'\n');

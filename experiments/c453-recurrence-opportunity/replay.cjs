'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs AUDITED_C404_C406_C407_EXPECTED');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='0313da394f5e710119ec7fa424cc8862ed1e457cece94e31c69d9ae7e95b054e')throw Error('different prior aggregate bytes');
const {c404,c406,c407}=JSON.parse(b.toString('utf8'));
const W=[61,80,96,115],matches=W.map(K=>c407[K].both+c407[K].exactOnly);
if(c406.exactPairs!==1||matches.some(n=>n<1)||new Set(W.map((K,i)=>K-matches[i])).size!==1)
  throw Error('single repeat with positive unit-slope exposure is not established');
const d=W[0]-matches[0],Kmax=W.at(-1);
if(d<4)throw Error('not a nonoverlap pair');
const Nmin=2*Kmax-1-d;
function containingGroups(n,i,j,k){
  return Math.max(0,Math.min(i,n-k)-Math.max(0,j-k+1)+1);
}
// A purely constructed geometry attaining the lower bound, not actual corpus coordinates.
const witnessI=Kmax-1-d,witnessJ=Kmax-1;
if(witnessI<0||W.some((k,i)=>containingGroups(Nmin,witnessI,witnessJ,k)!==matches[i]))
 throw Error('sharpness consistent with exposure counts not verified');
const choose2=m=>m<2?0:m*(m-1)/2;
const spans={},hidden={};
for(const [tag,S] of Object.entries(c404.branches)){
 const out={},unseen={};
 for(const [w,A] of Object.entries(S.edition)){
   const m0=A.strata.sameDisjoint.all;let v=0;
   while(v<A.windows&&choose2(v+1-3)<=m0)v++;
   if(v<1||v>A.windows||choose2(v-3)>m0||(v<A.windows&&choose2(v-2)<=m0))throw Error('same-row pair bound inconsistent');
   out[w]={sameRowDisjointPairs:m0,eligibleFourWordStarts:A.windows,eligibleStartsPerSingleFragmentUpperBound:v,
       contiguousAdmittedWordsPerFragmentUpperBound:v+3};
   const T=A.slotOpportunities,E=A.windows,U=A.unreadableWindows,G=Object.values(A.strata);
   if(T!==E+U||E<=0||G.some(x=>x.exact!==0)||G.reduce((s,x)=>s+x.all,0)!==choose2(E))
      throw Error('C455 requires all observed pairs screened and no distinct starts repeating');
   unseen[w]={slotOpportunities:T,observedDistinctWindows:E,unobservedWindows:U,
     potentialOccurrencesOfAnyOneTypeUpperBound:U+1,
     potentialExactRepeatPairsUpperBound:choose2(U+1),allSlotPairs:choose2(T)};
 }
 spans[tag]=out;hidden[tag]=unseen;
}
const N=BigInt(c406.contiguousWindows),M=BigInt(c406.variantPairs),C=BigInt(c406.variantChapters);
const q2=x=>x*(x-1n)/2n;
const within=q2(M-C+1n),across=q2(M)-within;
if(N<4n||M<C||C<1n||within<0n||across<0n)throw Error('variant pair guarantee invalid');
const gcd=(a,b)=>b?gcd(b,a%b):a;
const F=(n,d)=>{const g=gcd(n,d);return [String(n/g),String(d/g)];};
const den=N*(N-1n)*(N-2n)*(N-3n),refEligible=BigInt(c406.nonoverlapPairs);
const probability={};
for(const k of W){
 const K=BigInt(k),p2=K*(K-1n)*(N-2n)*(N-3n),p3=K*(K-1n)*(K-2n)*(N-3n),p4=K*(K-1n)*(K-2n)*(K-3n);
 if(p2<p3||p3<p4||p4<0n||den<p2)throw Error('invalid combination bounds');
 const upper=M*p2,lower=upper-within*p3-across*p4,A=c407[k];
 probability[k]={
   contiguousKnownEditionGroups:A.total,
   contiguousGroupsWithExact:A.both+A.exactOnly,contiguousGroupsWithVariant:A.both+A.variantOnly,
   contiguousEligiblePairsPerGroup:choose2(k-3),
   dispersedOneExactPairInclusionProbability:F(p2,den),
   dispersedAtLeastOneVariantLowerBound:F(lower>0n?lower:0n,den),
   dispersedAtLeastOneVariantUpperBound:F(upper<den?upper:den,den),
   dispersedEligiblePairCountExpectation:F(refEligible*p2,den)
 };
}
console.log(JSON.stringify({
 c453:{numberOfReferenceExactPairs:c406.exactPairs,
       uniqueReferencePairDistanceInNormalizedStarts:d,
       containingNormalizedChapterStartsLowerBound:Nmin,
       referenceRepeatSpanInWords:d+4,
       noActualStartCoordinatesRecovered:true,manuscriptContinuousRunUpperBounds:spans},
 c454:{referenceStarts:Number(N),referenceVariantPairs:Number(M),variantPositiveReferenceChapters:Number(C),
       maximumWithinChapterVariantPairCombinations:Number(within),minimumCrossChapterVariantPairCombinations:Number(across),probability},
 c455UnconstrainedMissingWindowBounds:hidden,
 originalSourcesRead:false,actualManuscriptProbabilityEstimated:false
}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["9d792be6918a88f7af52ae286ffdbc5a0181595f0f8cbae26eb511f0dd40724d","b82857611639a7f2f40d38ada242ca6af022684e84c818f4303c7e3641a8a681"];
if(process.argv.length!==4)throw Error('pass earlier paired-label archive result and method');
const previous=JSON.parse(process.argv.slice(2).map((v,i)=>{const b=fs.readFileSync(v);if(sha(b)!==pins[i])throw Error('wrong archive');return b.toString('utf8')})[0]);
if(!previous.C683.unorderedModeNecessaryAndSufficient.includes('count profiles'))throw Error('wrong scope');
function* subsets(n,r,start=0,a=[]){
 if(!r){yield a;return}
 for(let i=start;i<=n-r;i++)yield* subsets(n,r-1,i+1,[...a,i]);
}
const key=(A,I)=>A.map(a=>I.map(j=>a[j]).join(',')).sort().join(';');
const full=(A,k)=>key(A,Array.from({length:k},(_,i)=>i));
function compare(A,B,r,k){
 let total=0, equal=0;
 for(const I of subsets(k,r)){total++;if(key(A,I)===key(B,I))equal++;}
 return {testedSubsets:total,matchingProjectedMultisets:equal};
}
function parity(r,k){
 const X=[],Y=[];
 for(let n=0;n<1<<(r+1);n++){
  const v=Array.from({length:r+1},(_,s)=>(n>>s)&1),sum=v.reduce((a,b)=>a+b,0);
  const x=[...v.map(v=>2*v+1),...Array(k-r-1).fill(2)];
  (sum%2?Y:X).push(x);
 }
 return [X,Y];
}
const C687={positiveAndNegativeVolumeLowerBoundForNonzeroIntegerTrade:'2^r',
 positiveAndNegativeDistinctProfileSupportLowerBoundEvenForRealSignedWeights:'2^r',
 projectionSpansAllRCoordinateSubsets:true,appliesOnlyToExactPerSlotCountsAndFixedSlots:true};
const C688=[];
for(let r=1;r<=5;r++){
 const k=r+2,[a,b]=parity(r,k);
 const q=compare(a,b,r,k);
 if(q.testedSubsets!==q.matchingProjectedMultisets||full(a,k)===full(b,k))throw Error('parity obstruction failed');
 C688.push({dimensions:k,localSubsetSize:r,activeSizeInEachVersion:a.length,...q,jointMultisetEqual:false,uniformWordLengthsAcrossAllSlots:true,
  everyProfilePositiveInEveryWord:[...a,...b].every(v=>v.every(n=>n>=1))});
}
const C689={padWithZeroProfilesUpToCommonKnownUpperBound:true,
 partialProjectionMatchesDoNotRequireTheProjectionToExposeEveryActiveSymbol:true,
 pooledMaximumSymbols:11,minimalGuaranteedSubsetOrder:4,
 canWitnessAnyFullIncompatibilitySomewhereInFourFixedWordsWithEnoughWords:true,
 checkingFourSelectedSubsetsOnlyIsNotAUniversalGuarantee:true};
const k=5,[a,b]=parity(3,k);
const fill=Array.from({length:3},()=>Array(k).fill(2));
const witness=compare([...a,...fill],[...b,...fill],3,k);
if(witness.testedSubsets!==witness.matchingProjectedMultisets||full([...a,...fill],k)===full([...b,...fill],k))throw Error('11-symbol case failed');
const C690={sameExactlyElevenActiveProfilesInEachSide:true,localOrder3Obstruction:witness,
 compatibleOnAllTriplesButIncompatibleOnWhole:true,
 noObservedFullMutualTruthOrManuscriptMap:true};
function* multi(N,r,start=0,x=[]){if(!r){yield x;return}for(let i=start;i<N;i++)yield* multi(N,r-1,i,[...x,i]);}
const S=Array.from({length:8},(_,n)=>Array.from({length:3},(_,s)=>(n>>s)&1)), st=[];
for(let n=1;n<=4;n++){
 let found=0,N=0;const seen=new Map();
 for(const ii of multi(S.length,n)){
  N++;const AA=ii.map(i=>S[i]), pr=[...subsets(3,2)].map(I=>key(AA,I)).join('|'), f=full(AA,3);
  if(seen.has(pr)&&seen.get(pr)!==f)found++;
  else seen.set(pr,f);
 }
 st.push({profileCount:n,syntheticMultisetsExamined:N,nonmatchingFullMultisetsWithSamePairProjections:found});
 if(n<4&&found)throw Error('minimum-size threshold failed');
}
if(st[3].nonmatchingFullMultisetsWithSamePairProjections===0)throw Error('no sharp witness enumerated');
const C691={threeCoordinateBinaryProjectionCheck:st,
 orderedWordModelCanUseADifferentPairwiseConsistencyCriterion:true,
 changingTargetCandidateBySubsetInvalidatesTheClaim:true};

const k2=7,r2=4, U=[...subsets(k2,r2)], tested=[];
for(const missing of U){
 const X=[],Y=[];
 for(let bib=0;bib<(1<<r2);bib++){
  const v=Array(k2).fill(2);let z=0;
  for(const [j,i] of missing.entries()){const bit=bib>>j&1;v[i]=1+2*bit;z+=bit;}
  (z%2?Y:X).push(v);
 }
 for(let j=0;j<3;j++){X.push(Array(k2).fill(2));Y.push(Array(k2).fill(2));}
 const bad=U.filter(I=>key(X,I)!==key(Y,I));
 if(bad.length!==1||String(bad[0])!==String(missing)||X.length!==11||Y.length!==11)throw Error('single-omission witness failed');
 tested.push(missing);
}
const C692={oneDesignatedFourSlotSubsetCanBeTheOnlyFailedProjection:true,
 checksOfEachDesignatedOmissionInSevenSlots:tested.length,profilesEachSide:11,
 rulesOutAnyPrespecifiedSubsetOmissionAsAUniversalTest:true,
 notALowerBoundAgainstAdaptiveAlgorithmsThatReadOtherInformation:true};
console.log(JSON.stringify({C687,C688,C689,C690,C691,C692,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==5)throw Error('C498 and C339 anonymous expected files, plus C339 static replay required');
const src=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(src).digest('hex')!=='2e5edd3bb1823034249b7231f8099500448393520cdd2227fb50c74180b74d3d')
 throw Error('predecessor SHA');
const old=JSON.parse(String(src)).C498;
const h=q=>(q<=0||q>=1)?0:-q*Math.log2(q)-(1-q)*Math.log2(1-q);
const near=(a,b)=>Math.abs(a-b)<1e-9,pretty=x=>Number(x.toFixed(12));
function moments(d){return d.reduce((s,[q,w])=>[s[0]+w*q,s[1]+w*h(q),s[2]+w*Math.min(q,1-q),s[3]+w],[0,0,0,0]);}
const p=.25, Hp=h(p), I=Hp-.5, t=I/Hp;
const ua=[[0,.5],[.5,.5]],vb=[[0,t*(1-p)],[1,t*p],[p,1-t]];
const dA=[],dB=[],common=[];
for(const [i,[qa,wa]] of ua.entries())for(const [j,[qb,wb]] of vb.entries()){
 dA.push([qa,wa*wb]);dB.push([qb,wa*wb]);common.push([i,j,pretty(wa*wb)]);
}
const A=moments(dA),B=moments(dB);
if(!near(A[0],p)||!near(B[0],p)||!near(A[1],B[1])||!near(A[2],p)||!near(1-B[2],.75+t/4))throw Error('coupled cue margins');
const C823={syntheticSameTruthMarginal:p,syntheticSameCueMarginal:common,
 conditionalEntropyBits:[pretty(A[1]),pretty(B[1])],mutualInformationBits:pretty(I),
 baseBayesAccuracy:1-p,withCueBayesAccuracy:[pretty(1-A[2]),pretty(1-B[2])],
 idealLogLossImprovementBitsBoth:pretty(I),actualManuscriptMeaningLabelsNotObserved:true};
function hinv(H){
 if(H<=0)return 0;if(H>=1)return .5;
 let a=0,b=.5;
 for(let j=0;j<65;j++){let m=(a+b)/2;if(h(m)>H)b=m;else a=m;}
 return (a+b)/2;
}
function check(p,H){
 const Hp=h(p),e=hinv(H);
 let lo,hi;
 if(H>=2*p){
  if(near(Hp,2*p))lo=[[p,1]];
  else{
   const u=(H-2*p)/(Hp-2*p);
   lo=[[p,u],[.5,(1-u)*2*p],[0,(1-u)*(1-2*p)]];
  }
 }else lo=[[0,1-p-H/2],[.5,H],[1,p-H/2]];
 if(near(e,.5))hi=[[.5,1]];
 else{
  const u=(p-e)/(1-2*e);
  hi=[[e,1-u],[1-e,u]];
 }
 if([...lo,...hi].some(([,w])=>w < -1e-9))throw Error('posterior probability');
 const l=moments(lo),r=moments(hi);
 const gains=[Math.max(0,p-H/2),p-e];
 for(const m of [l,r])if(!near(m[0],p)||!near(m[1],H)||!near(m[3],1))throw Error('posteriors have wrong moments');
 if(!near(p-l[2],gains[0])||!near(p-r[2],gains[1]))throw Error('sharp accuracy endpoints');
 return gains.map(pretty);
}
let n=0;
for(let i=0;i<=200;i++)for(let j=0;j<=200;j++){
 const p=i/400;check(p,h(p)*j/200);n++;
}
const C824={binaryTruthAndUnrestrictedCueSupport:true,
 sharpPopulationBayesAccuracyGain:['max(0, p - H/2)','p - inverse_binary_entropy_on_0_to_half(H)'],
 Hdefinition:'h(p) - I(X;Y) in bits',
 informationCanLeaveAccuracyUnchangedUpTo:'h(p) - 2*p',
 syntheticPointPQuarterConditionalEntropyHalf:check(.25,.5),
 endpointParameterGridChecks:n,
 noEmpiricalSemanticAccuracyEstimated:true};
const pos=old.includingTarget['111'],nTrials=old.eligibleControlsAllThree+1;
if(pos!==3||nTrials!==9)throw Error('C498 cohort');
const v=1;
const lo=Math.max(0,pos+v-nTrials),hi=Math.min(pos,v);
const C825={archivedSegmentationCoveragePositivePositions:[pos,nTrials],
 assumedForIllustrationOnlySemanticPositiveCount:v,possiblePositiveOverlap:[lo,hi],
 binaryAccuracyCountIfExactlyOnePositiveAssumptionHolds:[nTrials-pos-v+2*lo,nTrials-pos-v+2*hi],
 alwaysNegativeAccuracyCountUnderSameAssumption:nTrials-v,actuallyObservedSemanticPositiveCount:null,
 structuralPositiveIsNotExternalMeaningTruth:true,originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
const knownSrc=fs.readFileSync(process.argv[3]),knownMethod=fs.readFileSync(process.argv[4]);
for(const [d,h0] of [[knownSrc,'48bdac1249decdc7269d24d015bab60f10f5b5141157d39fa62bf60945cfdbc0'],
 [knownMethod,'938fc7d9c481be68ec666ab44b5a5c7053c044633b9a604afc4a07406b9e9766']])
 if(crypto.createHash('sha256').update(d).digest('hex')!==h0)throw Error('known-text prior file SHA');
const known=JSON.parse(String(knownSrc)),two=known['2'],Q=two.noisy,W=two.windows,T=Q*W;
if(Q!==77||W!==13824)throw Error('comparison count scope');
function get(l,j){
 const r=known[l][j].locations;
 const h=known[l][j].chapters;
 return {unique:r[0],trueCount:r[0]+r[1],wrongs:r[4],ambiguous:r[1],wrongOnly:r[2],none:r[3],
  chapterUnique:h[0],chapterTrueCount:h[0]+h[1],chapterWrongs:h[4]};
}
const N=get('2','N'),S=get('2','S'),M=get('2','M');
const metrics=b=>({locationPairBinaryAccuracy:pretty((T-(Q-b.trueCount)-b.wrongs)/T),
 queriesWithTrueLocationCandidate:b.trueCount,queriesWithOnlyTrueCandidate:b.unique,wrongLocationPairs:b.wrongs});
const C826={artificiallyShiftedTwoWordQueries:Q,eligibleLocationsPerQuery:W,pairedClassificationDecisions:T,
 soleGoldPositionPerQuery:true,N:metrics(N),S:metrics(S),M:metrics(M),allNegative:metrics({trueCount:0,unique:0,wrongs:0}),
 trueCandidateInclusionWithAuthorizedRepairIsByConstruction:true,
 actualKnownLatinEditionNotAnUnknownLanguageOrManuscriptTruth:true};
function uniformBounds(a,cap,n){
 const total=a.wrongs,t=a.ambiguous,flat=Math.floor(total/t),r=total-flat*t;
 if(!t||total<t||flat+r/t>cap||a.trueCount!==n)throw Error('only always-included ambiguous cases here');
 const mostEqual=Array.from({length:t},(_,j)=>flat+(j<r));
 const concentrated=Array(t).fill(1);
 let rest=total-t;
 for(let i=0;i<t&&rest>0;i++){const v=Math.min(rest,cap-1);concentrated[i]+=v;rest-=v;}
 if(rest)throw Error('finite candidate cap');
 const freq=z=>z.reduce((h,v)=>{h[v]=(h[v]??0)+1;return h;},{});
 const rate=xs=>pretty((a.unique+xs.reduce((s,u)=>s+1/(1+u),0))/n);
 const C=a.chapterWrongs,chromax=Q-1;
 if(a.chapterTrueCount!==n||a.chapterUnique!==a.unique||total<C||C<t||
    mostEqual.reduce((z,w)=>z+Math.min(w,chromax),0)<C)throw Error('chapter margin gate');
 const chapBase=Array(t).fill(1);
 let rem=C-t;
 for(let i=0;i<t&&rem>0;i++){
  const grow=Math.min(chromax-1,rem);
  chapBase[i]+=grow;rem-=grow;
 }
 if(rem)throw Error('chapter capacity');
 const chapExtreme=chapBase.slice();rem=total-C;
 for(let i=0;i<t&&rem>0;i++){
  if(chapBase[i]!==chromax)continue;
  const grow=Math.min(cap-chromax,rem);
  chapExtreme[i]+=grow;rem-=grow;
 }
 if(rem)throw Error('the chosen extremal fixture requires saturated chapters');
 for(let i=1;i<=t;i++){
  const pref=chapExtreme.slice(0,i).reduce((a,b)=>a+b,0);
  const top=Math.min(i*cap,total-Math.max(t-i,C-chromax*i));
  if(pref!==top)throw Error('chapter-aware majorization');
 }
 return {unit:'uniform query, then uniform candidate location',
  exactEndpointsInRelaxationUsingOnlyLocationMargins:[rate(mostEqual),rate(concentrated)],
  extremeFeasibleWrongCountHistogramLower:freq(mostEqual),extremeFeasibleWrongCountHistogramNaiveUpper:freq(concentrated),
  exactEndpointsInRelaxationAlsoUsingChapterMargins:[rate(mostEqual),rate(chapExtreme)],
  maxRateChapterAwareWrongLocationHistogram:freq(chapExtreme),totalWrongChapterIncidences:C};

}
const C827={twoWordS:uniformBounds(S,W-1,Q),twoWordM:uniformBounds(M,W-1,Q),
 twoWordNUniformCandidateGoldRate:0,actualPerQueryFrequenciesNotReconstructed:true};
const C828={nesting:'N subset S subset M for each query',dataAreArtificialShiftsInAKnownEdition:true,
 SToM:Object.fromEntries(['2','3','4','10'].map(l=>{
   const S0=get(l,'S'),M0=get(l,'M');
   if(S0.trueCount!==Q||M0.trueCount!==Q||S0.unique<M0.unique||S0.wrongs>M0.wrongs)throw Error('nesting count allowance');
   return [l,{newTrueLocations:0,addedWrongLocationPairs:M0.wrongs-S0.wrongs,
    formerlyUniqueTrueQueriesNowAmbiguous:S0.unique-M0.unique,
    lowerBoundOnAverageUniformCandidateHitRateDropFraction:[S0.unique-M0.unique,2*Q]}];
 })),actualNamedCandidateLocationsNotDisclosed:true,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C823},{C824},{C825},{C826},{C827},{C828}])console.log(JSON.stringify(x));


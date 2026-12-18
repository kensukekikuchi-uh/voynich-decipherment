'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["78656baee003d54b6248d9b970af0c1b4249814229431e6decce1e16e741da20","4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0","ba1048300ab7b056fabde4af8290db2b1356a203b4b8f7dd76a8791569f5d605"];
if(process.argv.length!==5)throw Error('pass three pinned aggregate results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===1?t.trim().split('\n').map(JSON.parse):JSON.parse(t);});
function cueExperiment(archive){
const modes=Object.keys(archive.C494), variants=['H','consensus'];
const s=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((a,b)=>a+b,0),pop=x=>{let n=0;while(x){n+=x&1;x>>=1;}return n;};
const boundary=[];
for(const [panel,A] of Object.entries(archive.C496))for(const [mode,x] of Object.entries(A)){
 const drops=x.lostTruePredictions+x.lostFalsePredictions;
 if(x.B1[0]-x.B2[0]+x.B1[1]-x.B2[1]!==drops)throw Error('wrong set nesting');
 boundary.push({panel,mode,oldEligibleGaps:sum(x.B1),positionsWhosePredictionsDiffer:drops,cutAccordingToOldEditCountAmongThose:x.lostTruePredictions});
}
function toSlots(Strata){
 const out=[];
 for(const [len,counts] of Object.entries(Strata))for(let i=0;i<4;i++)for(const j of s(counts[i]))out.push({len,role:~~(i/2),v:i%2===0?1:0});
 return out;
}
function range(A){
 let max=0,min=0,pairs=0;
 const bins=new Map();for(const x of A){if(!bins.has(x.len))bins.set(x.len,[[],[]]);bins.get(x.len)[x.role].push(x.v);}
 for(const [P,S] of bins.values()){
  const both=Math.min(P.length,S.length),P1=sum(P),S1=sum(S);
  if(!both)continue;
  pairs+=both;
  const loP=Math.max(0,both-(P.length-P1)),hiP=Math.min(P1,both),loS=Math.max(0,both-(S.length-S1)),hiS=Math.min(S1,both);
  min+=loP-hiS;max+=hiP-loS;
 }
 return {min,max,pairs};
}
function strictOtherwise(A,omit){
 let B=A.filter((_,i)=>i!==omit), n=B.length;
 const threshold=[Infinity,Infinity,Infinity,Infinity],zeros=range(B), fixtures=1<<n;
 for(let u=0;u<fixtures;u++){
  const flips=pop(u),V=B.map((x,i)=>({...x,v:((u>>i)&1)^x.v})),T=range(V);
  if(T.pairs!==zeros.pairs)throw Error('counts changed');
  const c=[T.min<=0,T.min<0,T.max<=0,T.max<0];
  for(let i=0;i<4;i++)if(c[i])threshold[i]=Math.min(threshold[i],flips);
 }
 return {threshold:threshold.map(q=>Number.isFinite(q)?q:null),fixtures,base:[zeros.min,zeros.max,zeros.pairs]};
}
const result=[]; let omissionsAgree=true;
for(const mode of modes)for(const variant of variants){
 const A=toSlots(archive.C494[mode][variant].strata), none=strictOtherwise(A,-1), any=[none,...s(A.length).map(i=>strictOtherwise(A,i))];
 const hist={};
 for(const z of any.slice(1)){const id=[z.base[2],z.base[0],z.base[1]].join();hist[id]=(hist[id]||0)+1;}
 const old=archive.C497[mode][variant].typeOmissionCounts;
 omissionsAgree=omissionsAgree&&Object.keys(hist).sort().join()===Object.keys(old).sort().join()&&Object.keys(hist).every(k=>hist[k]===old[k]);
 result.push({mode,variant,typesAtScoredLengths:A.length,baselineMinMaxAndPairs:none.base,withoutOmissionMinimumFlips:none.threshold,
  underAnyAtMostOneOmissionSmallestPossibleMinimumFlips:none.threshold.map((v,i)=>Math.min(...any.filter(z=>z.threshold[i]!==null).map(z=>z.threshold[i]))),
  underExactlyOneOmissionLargestMinimumFlips:none.threshold.map((v,i)=>Math.max(...any.slice(1).filter(z=>z.threshold[i]!==null).map(z=>z.threshold[i]))),
  artificialFlipOmissionSettings:sum(any.map(x=>x.fixtures))
 });
}
return {C717:{boundary,pairLossOrderingAtOneDisputedPoint:{goldCut:'B1 better',goldNoCut:'B2 better',unadjudicated:'relative ordering under independent gold unknown'},samePredictionSetsHaveEqualPairedLoss:true,actualTargetTruthJudgments:0},C718:{order:['some maximum matching nonpositive','some maximum matching negative','all maximum matchings nonpositive','all maximum matchings negative'],results:result},C719:{baselineOmissionOnlyReproduced:omissionsAgree,theCombinedModelDoesNotModelSlotReclassificationAsARealLetterSubstitution:true},independentlyVerifiedManuscriptReadings:0};
}
function referenceSensitivity(v,capData){
const editions=v.map(x=>x[0]), sourceRowIndex=7;
const rows=v.map(x=>x[1][sourceRowIndex]);
if(rows.some(x=>x[0]!=='f102v2'||x[1]!=='f36r'||x[5]!==0||x[6]!==0))throw Error('target scope');
const counts=rows.map(x=>x[7]),cap=Math.min(...editions.map(ed=>capData.report[ed].C524.eligibleReferenceFaceCap));
const n=counts.map(x=>x[0]),m=counts.map(x=>x[1]),neg=n.map((x,i)=>x-m[i]),maxK=Math.min(...n);
if(n.reduce((x,y)=>x+y,0)>cap||n.join()!=='42,35,36'||m.join()!=='28,15,29')throw Error('count scope');
const pairs=[[0,1],[0,2],[1,2]], idx=(a,b,c)=>(a*(m[1]+1)+b)*(m[2]+1)+c, states=(m[0]+1)*(m[1]+1)*(m[2]+1);
const NIL=100000;
let minDP=new Int16Array(states).fill(99),maxDP=new Int16Array(states).fill(-99);minDP[0]=maxDP[0]=0;
const stats=[];
for(let k=0;k<=maxK;k++){
 const L=n.map((x,i)=>Math.max(0,k-neg[i])), U=n.map((x,i)=>Math.min(k,m[i]));
 const pv=pairs.map(([i,j])=>[Math.max(0,L[i]+L[j]-k),Math.min(U[i],U[j])]);
 const tv=[Math.max(0,L[0]+L[1]+L[2]-2*k),Math.min(...U)];
 const di=pairs.map(([i,j])=>[L[i]-U[j],U[i]-L[j]]);
 let bound=[NIL,-NIL];
 for(let i=L[0];i<=U[0];i++)for(let j=L[1];j<=U[1];j++)for(let a=L[2];a<=U[2];a++){
  const q=idx(i,j,a);
  if(minDP[q]===99)continue;
  bound[0]=Math.min(bound[0],minDP[q]);bound[1]=Math.max(bound[1],maxDP[q]);
 }
 const lo=Array.from({length:k+1},(_,i)=>i).find(q=>L.reduce((sum,a)=>sum+Math.max(0,a-q),0)<=k-q);
 const hi=Math.min(k,Math.floor(U.reduce((x,y)=>x+y,0)/2),U.reduce((x,y)=>x+y,0)-Math.max(...U));
 if(bound.join()!==[lo,hi].join())throw Error('candidate histogram formula');
 stats.push({commonReferenceCount:k,commonPositivesBounds:L.map((x,i)=>[x,U[i]]),anyTwoPositiveFaceBounds:bound,eachPairPositiveOverlapBounds:pv,allThreePositiveFaceBounds:tv,withinCommonCountDifferenceBoundsByOrderedPair:di});
 const R=new Int16Array(states).fill(99),Q=new Int16Array(states).fill(-99);
 for(let a=0;a<=Math.min(k,m[0]);a++)for(let b=0;b<=Math.min(k,m[1]);b++)for(let c=0;c<=Math.min(k,m[2]);c++){
  const z=idx(a,b,c);
  if(minDP[z]===99)continue;
  for(let p=0;p<8;p++){
   const d=(p>>2)&1,e=(p>>1)&1,f=p&1,cost=Number(d+e+f>=2);
   if(a+d>m[0]||b+e>m[1]||c+f>m[2])continue;
   const q=idx(a+d,b+e,c+f);R[q]=Math.min(R[q],minDP[z]+cost);Q[q]=Math.max(Q[q],maxDP[z]+cost);
  }
 }
 minDP=R;maxDP=Q;
}
const kmin=stats.find(x=>x.anyTwoPositiveFaceBounds[0]>0).commonReferenceCount;
const named=pairs.map((a,i)=>stats.find(x=>x.eachPairPositiveOverlapBounds[i][0]>0)?.commonReferenceCount??null);
const directional=pairs.map((a,i)=>[
 stats.find(x=>x.withinCommonCountDifferenceBoundsByOrderedPair[i][0]>0)?.commonReferenceCount??null,
 stats.find(x=>x.withinCommonCountDifferenceBoundsByOrderedPair[i][1]<0)?.commonReferenceCount??null
]);
if(kmin!==21||named.join()!=='35,22,28'||stats[maxK].anyTwoPositiveFaceBounds[0]!==15||stats.some(x=>x.allThreePositiveFaceBounds[0]!==0))throw Error('wrong boundary');

function canUseBelow(X){
 const output=[0,0,0];
 for(let mask=0;mask<8;mask++)for(let i=0;i<3;i++)if(mask&(1<<(2-i)))output[i]+=X[mask];
 return [X.reduce((o,a)=>o+a,0),output,X.reduce((o,a,i)=>o+(([3,5,6,7].includes(i))?a:0),0),X[7]];
}
// Order binary membership from 000 through 111.
const a=[0,13,0,1,7,0,0,14],b=[0,4,1,9,1,15,5,0];
const examples=[canUseBelow(a),canUseBelow(b)];
if(examples[0].flat().join()!=='35,21,15,28,15,14'||examples[1].flat().join()!=='35,21,15,28,29,0')throw Error('anonymous endpoint example');
return {C720:{referenceTotals:n,referencePositiveTotals:m,explicitlySeparatelyUnmatchedProposedTargetInAllThree:true,sharedPhysicalReferencesActuallyCertified:0,maximumHypotheticalCommonPoolSize:maxK,minimumCommonPoolSizeForAnyTwoVersionPositiveFace:kmin,minimumCommonPoolSizeForEachPredeterminedPairPositiveFace:named,allThreePositiveCanBeZeroAtEveryHypotheticalSize:true},
C721:{editionOrder:editions,pairOrder:pairs.map(([i,j])=>[editions[i],editions[j]]),earliestCommonPoolSizeForGuaranteedPositiveOrNegativeCountDifferenceByOrderedPair:directional,minimumFacesPositiveInAtLeastTwoAcrossK:'max(0,k-20)',unknownCommonPoolCountBounds:stats},
C722:{sameMaximumCommonMarginsAnonymousEndpointExamples:examples,examplesOrder:['common denominator','three positive counts','any-two positives','all-three positives'],atK35AnyTwoPositiveFaceCountPlusThreeWayPositiveFaceCountAtLeast:29,modeledEventAllowsDifferentSourceLabelsAcrossVersions:true,independentComparabilityOrSemanticTruthNotEstablished:true}};
}
function run([cue,raw,cap]){return {...cueExperiment(cue),...referenceSensitivity(raw,cap)};}
console.log(JSON.stringify(run(previous)));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c","a9de1027d06f5b610195c110f3d0338e869466e5a8b47a10af331089efbd2f7d"];
if(process.argv.length!==4)throw Error('pass C239–242 archive output and method');
const x=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior archive drift');return b.toString('utf8')});
const old=x[0].trim().split('\n').map(JSON.parse).find(x=>x[0]==='IT')[1].onset[0];
const [archQ,archF]=old.placebos, arch=old.raw.slice(2);
const sum=a=>a.reduce((v,n)=>v+n,0), avg=a=>sum(a)/a.length, round=a=>Number(a.toFixed(9));
const signs=xs=>[1,-1,0].map(b=>xs.filter(x=>Math.sign(x)===b).length);
const groups=(a,k)=>([...new Set(a.map(x=>x.q))]).map(q=>sum(a.filter(v=>v.q===q).map(v=>v[k])));
const d0=arch[2]-0.25e-9,qb0=archQ[4]+0.35e-9,fact=archF[3], fb=archF[4];
const chosenPoolSizes=[[1,2,3],[1,1,2],[2,1,2],[3,1,2]];
const faceD=fact, priorQOnlyPositive=(53*d0-5*faceD+16)/22;
function make(bFaceInQ) {
 const target=[], ordinary=[]; let row=0,pool=0;
 function add(q,faceTs,sameCount,totalRef,values,baseline,faceScore){
  const n=10+pool++;
  for(let i=0;i<faceTs.length;i++)target.push({q,n,f:faceTs[i],d:values[i]});
  for(let i=0;i<totalRef;i++){
    const v=i<sameCount?faceScore:(totalRef*baseline-sameCount*faceScore)/(totalRef-sameCount);
    ordinary.push({q,n,f:i<sameCount?faceTs[0]:'R'+String(n),v,id:row++});
  }
 }
 for(const [i,[q,nMarked,nRef]] of chosenPoolSizes.entries()){
   add(q,Array(nMarked).fill('F'+i),nRef-1,nRef,Array(nMarked).fill(faceD),bFaceInQ,fb);
 }
 const qOnlyReference=(53*qb0-5*bFaceInQ)/48;
 const labels=[13,7,5], v4=labels.flatMap((n,i)=>Array(n).fill([priorQOnlyPositive,-1,0][i]));
 add(4,v4.map((_,i)=>'K'+Math.floor(i/5)),0,12,v4,qOnlyReference,0);
 let p=0;
 for(let q=1;q<=3;q++){
  const values=[priorQOnlyPositive,priorQOnlyPositive,priorQOnlyPositive,-1,-1,-1,0,...(q===3?[]:[0])];
  for(const [i,v] of values.entries())add(q,['P'+q+'_'+i%3],0,p++<15?6:5,[v],qOnlyReference,0);
 }
 function adjust(key){
  let N=0,U=new Set(),A=[];
  for(const r of target){
   const ref=ordinary.filter(b=>b[key]===r[key]&&b.n===r.n);
   if(!ref.length)continue;
   N+=ref.length;ref.forEach(b=>U.add(b.id));
   const B=avg(ref.map(x=>x.v));A.push({...r,b:B,e:r.d-B});
  }
  return {summary:[A.length,N,U.size,...['d','b','e'].map(k=>round(avg(A.map(x=>x[k])))),signs(groups(A,'e'))],A};
 }
 const raw=[target.length,new Set(target.map(x=>x.f)).size,round(avg(target.map(x=>x.d))),signs(target.map(x=>x.d)),signs(groups(target,'d'))];
 const Q=adjust('q'),F=adjust('f'), onQ=Q.A.filter(x=>x.f.startsWith('F'));
 function same(x,y){return JSON.stringify(x)===JSON.stringify(y)}
 if(!same(raw,arch)||!same(Q.summary,archQ)||!same(F.summary,archF)||onQ.length!==5)
  throw Error('archived full marked-row summary not matched by synthetic relaxation');
 return {raw,q:Q.summary,f:F.summary,impliedQuireAdjustedSharedFiveMean:round(avg(onQ.map(x=>x.e))),
  impliedQuireAdjustedSharedFiveSigns:signs(onQ.map(x=>x.e)),
  impliedQuireAdjustedSharedGroupSigns:signs(groups(onQ,'e')),
  faceReferencesIncludedInQuireForAllFive:true};
}
const C636={scope:'IT even-held comparison; structural scalar relaxation with one score per target/reference row',
 reportedRawSummary:arch,reportedQuireReferenceSummary:archQ,reportedFaceReferenceSummary:archF,
 syntheticOverlapReferenceInventories:{faceSubsetMarkedRows:5,distinctFaceRefs:5,faceUses:7,
 quireRefsForThoseFive:9,quireUsesForThoseFive:12,remainingQuireMarkedRows:48,remainingDistinctQuireRefs:142,remainingQuireUses:430}};
const C637=make(fb), C638=make(-0.5);
const C639={fromIdenticalReportedAggregateOneWorldKeepsTheSameFiveNegativeAnotherTurnsAllFivePositive:true,
 requiredNewMeasurement:'quire-adjusted score restricted to the face-supported targets, preferably with paired group information',
 cannotInferActualDiscreteTrainedCharacterScoreGridFromSyntheticExamples:true,
 actualReferencesOrCounterfactualScoresObserved:false};

function matchExtremes(M,U,N){
 const cache=new Map();
 function f(m,u,n){
  if(m===0||u===0)return (m===0&&u===0&&n===0)?[0,0]:null;
  if(n<Math.max(m,u)||n>m*u)return null;
  const key=m+':'+u+':'+n;
  if(cache.has(key))return cache.get(key);
  let lo=Infinity,hi=-Infinity;
  for(let a=1;a<=m;a++)for(let b=1;b<=u&&a*b<=n;b++){
   const h=f(m-a,u-b,n-a*b);
   if(!h)continue;
   const c=Math.min(a,b);
   lo=Math.min(lo,c+h[0]);hi=Math.max(hi,c+h[1]);
  }
  const o=Number.isFinite(lo)?[lo,hi]:null;
  cache.set(key,o);return o;
 }
 return f(M,U,N);
}
const C640=[],C642=[];
for(const [edition,a] of x[0].trim().split('\n').map(JSON.parse))for(const [fold,onset] of a.onset.entries()){
 const [M,N,U]=onset.placebos[1], parity=fold===0?'even':'odd';
 const mm=matchExtremes(M,U,N);
 if(!mm)throw Error('archive class feasibility failed');
 C640.push({edition,heldQuireParity:parity,markedRows:M,ordinaryRows:U,referenceUsesBeforeDisjointMatching:N,
  simultaneousPairsWithoutReusingEitherRowBounds:mm,
  whenPairingAllTargetsRepeatedControlAssignmentsNecessaryBounds:[M-mm[1],M-mm[0]],
  noComparison:M===0});
 if(M===0){C642.push({edition,heldQuireParity:parity,status:'no comparison'});continue;}
 const t=U-M;
 if(!(t<=0||N*t<M*t+M*M))throw Error('not excluded by this aggregate condition');
 C642.push({edition,heldQuireParity:parity,surplusControls:t,
  eligibleComparisonUses:N,requiredComparisonUseLowerBoundWhenSurplusPositive:t<=0?null:[M*t+M*M,t],
  completeNoReusePairingAfterAnyOneKnownOrdinaryRowLossImpossible:true});
}
function choices(m,u,n,seq,lower,ans){
 if(!m||!u){if(m===0&&u===0&&n===0)ans.push(seq);return}
 for(let a=1;a<=m;a++)for(let b=1;b<=u&&a*b<=n;b++){
  const id=a*16+b;if(id<lower)continue;
  choices(m-a,u-b,n-a*b,[...seq,[a,b]],id,ans);
 }
}
let cfg=[];choices(6,6,11,[],0,cfg);
const C641={edition:'RF',heldQuireParity:'even',possibleCountConfigurations:cfg,
 noReuseMaximumEach:cfg.map(t=>sum(t.map(([a,b])=>Math.min(a,b)))),
 numberOfMaximumNoReuseAssignmentsInEachAbstractConfiguration:cfg.map(t=>t.reduce((n,[a,b])=>{
   const k=Math.min(a,b), h=Math.max(a,b);
   return n*Array.from({length:k},(_,i)=>h-i).reduce((a,b)=>a*b,1);
 },1)),
 actualMatchedRowsOrPhysicalIndependentFacesUnknown:true};
console.log(JSON.stringify({C636,C637,C638,C639,C640,C641,C642,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

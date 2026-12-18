'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14","af1d73633cf6168de83f3ba9dd372d9ff1f7bdf11f38aa2fe75dd7527bb5bb70"];
if(process.argv.length!==4)throw Error('pass two prior aggregate results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run(prior,existing){
const span=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((x,y)=>x+y,0),w=(c,n)=>String.fromCharCode(97+(c%26)).repeat(n);
const rich=(i,k)=>span(4).map(j=>w(i+j,k));
function artificial(good){
 const H=span(46).map(()=>[]),V=span(46).map(()=>[]);
 const long=span(11).map(j=>w(j+8,3));
 H[0]=[['a','b','c','d'],long];V[0]=[good?['a','b','c','d']:['aa','bb','cc','dd'],long];
 let type=4;
 for(let r=1;r<22;r++){
  const A=rich(r,type++),B=rich(r+11,type++);
  H[r]=[A];
  const yes=good?15:16;
  V[r]=r<=yes?[A]:r<=yes+2?[B,A]:[B];
 }
 for(let r=22;r<28;r++)V[r]=[rich(r,type++)];
 for(let j=0;j<31;j++)H[1].push(H[1][0]);
 for(let j=0;j<42;j++)V[1].push(V[1][0]);
 return [H,V];
}
const cache=(X,n)=>X.map(R=>R.flatMap(x=>span(Math.max(0,x.length-n+1)).map(i=>x.slice(i,i+n))));
const lit=z=>z.join('.');
function sig(z){
 const D=new Map();
 z.forEach((w,i)=>{for(const x of w){if(!D.has(x))D.set(x,Array(z.length).fill(0));D.get(x)[i]++;}});
 return [...D.values()].map(v=>v.join(',')).sort().join('|');
}
const fuse=(z,i)=>[...z.slice(0,i),z[i]+z[i+1],...z.slice(i+2)];
function shifts(z){
 const X=new Set([sig(z)]);
 for(let i=0;i<z.length;i++)if(z[i].length>1)for(const j of [i-1,i+1])if(j>=0&&j<z.length){
  for(const a of new Set(z[i])){const q=[...z];q[i]=q[i].replace(a,'');q[j]+=a;X.add(sig(q));}
 }
 return X;
}
function scoreboard(X,Y,n){
 const A=cache(X,n), B=cache(Y,n), ii={L:new Map(),E:new Map(),M:span(n-1).map(()=>new Map())};
 function set(map,k,i){if(!map.has(k))map.set(k,new Set());map.get(k).add(i);}
 B.forEach((list,i)=>{for(const z of list){set(ii.L,lit(z),i);set(ii.E,sig(z),i);for(let j=0;j<n-1;j++)set(ii.M[j],sig(fuse(z,j)),i);}});
 const F=['L','E','S','M'], zero=()=>Array(5).fill(0), sources=span(A.length).filter(i=>A[i].length), observed=sources.filter(i=>B[i].length);
 const result={denominators:[sources.length,observed.length,sum(B.map(z=>z.length)),B.filter(z=>z.length).length]};
 for(const f of F)result[f]={all:zero(),exposed:zero()};
 let specifiedOutcomes={};
 for(const i of sources){
  const z=A[i][0], L=ii.L.get(lit(z))||new Set(), E=ii.E.get(sig(z))||new Set();
  const S=new Set([...shifts(z)].flatMap(h=>[...(ii.E.get(h)||[])])),M=new Set(E);
  for(let j=0;j<n-1;j++)for(const k of (ii.M[j].get(sig(fuse(z,j)))||[]))M.add(k);
  [L,E,S,M].forEach((P,j)=>{
   const f=F[j],right=P.has(i),klass=right?(P.size===1?0:1):(P.size?2:3), extra=P.size-Number(right);
   if(i===0)specifiedOutcomes[f]=[right,P.size];
   result[f].all[klass]++;result[f].all[4]+=extra;
   if(B[i].length){result[f].exposed[klass]++;result[f].exposed[4]+=extra;}
  });
 }
 return {result,specifiedOutcomes};
}
const artificialOutcomes=[];
for(const good of [false,true]){
 const [H,V]=artificial(good), selected=[];
 for(const n of [4,10])for(const [direction,X,Y] of [['H>V',H,V],['V>H',V,H]]){
  const {result,specifiedOutcomes}=scoreboard(X,Y,n);
  if(JSON.stringify(result)!==JSON.stringify(prior.c341[n][direction]))throw Error('synthetic old row-count table mismatch');
  if(Object.values(specifiedOutcomes).some(v=>v.join()!==(n===10||good?'true,1':'false,0')))throw Error('synthetic response mismatch');
  selected.push({n,direction,specifiedOutcomes});
 }
 artificialOutcomes.push({targetedLongRowShortQuerySucceeds:good,selected});
}
const C727={twoArtificialSettingsMatchAllFrozenAggregateCellsAtFourAndTenWordsForLiteralIncidenceRepairMerge:artificialOutcomes,targetedLongRowActualShortFirstWindowMatchUnidentified:true,noSyntheticClaimForAnyOtherLengthOrC342:true};
const three=prior.c341['3'],four=prior.c342,H=three['H>V'],V=three['V>H'],outer=H.denominators[1],inner=four['H>V'].exposure[1];
if(outer!==V.denominators[1]||outer!==31||inner!==22||H.denominators[0]!==31||four['H>V'].exposure[0]!==22||three['V>H'].denominators[0]<four['V>H'].exposure[0])throw Error('old population mismatch');
for(const v of [H,V])for(const f of ['E','S'])if(JSON.stringify(v[f])!==JSON.stringify(v.L)||v.L.all[4]!==0)throw Error('old dictionary sets');
const outside=outer-inner, h=H.L.exposed[0],j=V.L.exposed[0];
const rng=x=>[Math.max(0,x-outside),Math.min(x,inner)], u=rng(h),v=rng(j),both=(a,b,N)=>[Math.max(0,a+b-N),Math.min(a,b)];
const common=[both(u[0],v[0],inner)[0],both(u[1],v[1],inner)[1]],all=both(h,j,outer),long=existing.C565.mutualAfterBounds;
const C728={sameNumberedCommonAtThreeWords:outer,threeWordReciprocalSameNumberedUniqueBounds:all,offDiagonalThreeWordEdgesObservedUnderL_E_S:0,threeWordCandidateRowSetsAreTheSameUnderL_E_S:true,threeWordReciprocalSameNumberedUniqueOnFourWordCommonSubset:common,commonSubsetSize:inner,fourWordE1ReciprocalSameNumberedUniqueBounds:long,threeWordSameNumberedHitsOutsideFourWordMutualEligibilityMinimumByDirection:[h-inner,j-inner],trueReciprocalEdgesNeedNotFallOutsideFourWordEligibility:true};
const C729={combineThreeWordAndFourWordOldUniqueMatchingAssumingFixedEditorialRows:{truePairUnionBounds:[Math.max(all[0],long[0]),Math.min(all[1]+long[1],outer)],additionalTruePairsOverLongAloneAtLeast:Math.max(0,all[0]-long[1]),separateTenWordRowMayCoincideWithOneOfBoth:true},threeMinusFourReciprocalReferenceCoverageNumeratorBoundsOnCommon22:[common[0]-long[1],common[1]-long[0]],notMatchedRelativePerformanceOnCommonPool:true,noOriginalMatchingOrTrueReadingVerified:true};
return {C727,C728,C729,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

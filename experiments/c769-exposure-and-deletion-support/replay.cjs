'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["b2ad53fe7adc33446b27417d310bdca0d83c5518746c47dd4578cb932012f4ca","7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4","9f5211f868312d8608b1fb839aef7b789a3f2fd74ddb0d72efb9514e0e6a861e"];
if(process.argv.length!==6)throw Error('pass four pinned anonymous archive results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function exposureAudit(P,archive){
if(P.C765.allowedComponentPairingsAtTwoObservedFactors.length!==2||archive.c386_387.tests.exposure.join()!=='2,0,2,4')throw Error('unsupported archived phrase grouping');
const ids=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((a,b)=>a+b,0), hist=a=>[...new Set(a)].map(n=>[n,a.filter(x=>x===n).length]);
const hiA=ids(7).map(()=>1),hiB=[2,...hiA];
const cases=[
 {id:'D3-D4 paired with R4-R6',high:hiA,low:[2,2,2,1,1,1,1],withinLowShared:1},
 {id:'D3-D4 paired with R4-R6',high:hiA,low:[3,2,2,1,1,1],withinLowShared:2},
 {id:'D3-D4 paired with R4-R6',high:hiA,low:[4,2,1,1,1,1],withinLowShared:2},
 {id:'D3-D4 paired with R4-R6',high:hiA,low:[3,3,1,1,1,1],withinLowShared:2},
 {id:'D3-R6 paired with D4-R4',high:hiB,low:[2,2,1,1,1,1],withinLowShared:1}
];
function tables(high,low){
 const H=hist(high),L=hist(low), HCount=H.map(x=>x[1]),LCount=L.map(x=>x[1]), out=[];
 function rec(cell,A,B,P){
  if(cell===H.length*L.length){
   out.push([...P,...H.flatMap(([h],i)=>ids(A[i]).map(()=>[h,0])),...L.flatMap(([l],i)=>ids(B[i]).map(()=>[0,l]))]);return;
  }
  const i=Math.floor(cell/L.length),j=cell%L.length;
  for(let k=0;k<=Math.min(A[i],B[j]);k++){
   const a=[...A],b=[...B];a[i]-=k;b[j]-=k;
   rec(cell+1,a,b,[...P,...ids(k).map(()=>[H[i][0],L[j][0]])]);
  }
 }
 rec(0,HCount,LCount,[]);return out;
}
function* chooseBudget(V,k,i=0,P=[]){
 if(k===0){yield P;return;}
 for(let j=i;j<V.length;j++){
  const h=V[j][0]+V[j][1];
  if(h<=k)yield*chooseBudget(V,k-h,j+1,[...P,j]);
 }
}
const globalSets=()=>({totalDistinct:new Set(),knownDistinct:new Set(),unknownDistinct:new Set(),unknownSharedAcrossPhrases:new Set(),unknownOccurrencesHigh:new Set(),unknownOccurrencesLow:new Set(),sharedAllAcrossPhrases:new Set(),knownHigh:new Set(),knownLow:new Set(),knownSharedAcrossPhrases:new Set(),unknownHigh:new Set(),unknownLow:new Set()});
const G=globalSets(), byUnknown={}, allRows=[];let feasibleMarkedAllocations=0;const singlyUnknownOccurrenceSplits=new Set();
for(const C of cases){
 const S=globalSets(),records=tables(C.high,C.low),seen=new Set();
 for(const v of records){const uniqueMarks=new Set();for(const P of chooseBudget(v,4)){
  const marked=P.map(i=>v[i]),h=sum(marked.map(x=>x[0])),l=sum(marked.map(x=>x[1])), K=v.length-P.length;
  if(h<1||l<1||K>11)continue;
  const markKey=marked.map(x=>x.join()).sort().join(';');if(uniqueMarks.has(markKey))continue;uniqueMarks.add(markKey);
  seen.add(JSON.stringify(v));feasibleMarkedAllocations++;if(P.length===1)singlyUnknownOccurrenceSplits.add([h,l].join());
  const found={totalDistinct:v.length,knownDistinct:K,unknownDistinct:P.length,unknownSharedAcrossPhrases:marked.filter(x=>x[0]&&x[1]).length,unknownOccurrencesHigh:h,unknownOccurrencesLow:l,sharedAllAcrossPhrases:v.filter(x=>x[0]&&x[1]).length, knownHigh:C.high.length-marked.filter(x=>x[0]).length,knownLow:C.low.length-marked.filter(x=>x[1]).length,knownSharedAcrossPhrases:v.filter((x,i)=>x[0]&&x[1]&&!P.includes(i)).length,unknownHigh:marked.filter(x=>x[0]).length,unknownLow:marked.filter(x=>x[1]).length};
  if(!byUnknown[P.length])byUnknown[P.length]=globalSets();
  for(const [k,x] of Object.entries(found)){S[k].add(x);G[k].add(x);byUnknown[P.length][k].add(x);}
  
 }}
 allRows.push({case:C,anonymousCrossPhraseCountTablesTested:records.length,eligibleCountTables:seen.size,allowedValues:material(S)});
}
function material(V){return Object.fromEntries(Object.entries(V).map(([k,v])=>[k,[...v].sort((a,b)=>a-b)]));}
return {C769:{cases:allRows,feasibleMarkedAllocations,sourceStructureCrossPhraseIdentitiesUnspecified:true,novelOccurrenceTotalFixedAtFour:true},C770:{anonymousExposureValuesGlobally:material(G),byNumberOfUnknownSymbols:Object.fromEntries(Object.entries(byUnknown).map(([k,v])=>[k,material(v)]))},C771:{ifExactlyOneDistinctUnseenCharacterItOccursInBothAndOccurrenceSplitsByHighLow:[...singlyUnknownOccurrenceSplits],observedActualComponentGlyphValueCounts:0,doesNotLinkPreviouslyUnexposedAgreedPAlphabetWithoutIndependentOverlap:true,independentlyVerifiedManuscriptReadings:0}};
}
function profiles(){
 const span=n=>Array.from({length:n},(_,i)=>i),pc=x=>{let q=0;while(x){q+=x&1;x>>=1;}return q;};
 const vals=[...span(7).map(i=>i+1),...span(8).map(i=>i+8)];
 const permBit=[ [0,2,1],[1,0,2],[2,1,0],[1,2,0],[2,0,1] ];
 const pp=permBit.map(P=>span(24).map(i=>(i&24)|P.reduce((a,j,k)=>a|(((i>>j)&1)<<k),0)));
 const stats={AwithUnionB:new Set(),AwithEachB:new Set(),BPair:new Set(),maximumBPair:new Set(),minimumBPair:new Set(),BTriple:new Set(),repeatAoccursInNumberOfB:new Set(),unionB:new Set(),whichRepeatClassesHaveA1:new Set()};
 const overlaps={};let raw=0,rigid=0,groups=new Map(),disjointBad=0;
const padding={laterThree:{},allFour:{},minLaterThree:{},minAllFour:{},profilesWithRepeatedFirstSymbolEligibleForOneFiller:0,profilesWithSingleOccurrenceFirstSymbolEligibleForOneFiller:0,profilesByFirstOverlap:{}};
 const tensor=Array(24).fill(0),part=([a,b,c,d])=>[a,b,c,d];
 const add=(dim,v,f)=>[dim[0]+(v>>3)*f,dim[1]+(v&1?f:0),dim[2]+(v&2?f:0),dim[3]+(v&4?f:0)];
 const target=[3,5,5,5];
 function sample(i,j,k){
  raw++;
  if(pp.some(P=>tensor.every((s,i)=>s===tensor[P[i]])))return;
  rigid++;
  const n=ids=>span(24).reduce((a,b)=>a+(ids(b)?tensor[b]:0),0);
  const A=n(x=>x>>3&&(x&7)), bs=[1,2,4].map(b=>n(x=>x>>3&&(x&b))), cross=[3,5,6].map(b=>n(x=>(x&b)===b));
  if(A===0)disjointBad++;
  A&&stats.AwithUnionB.add(A);
  bs.forEach(x=>stats.AwithEachB.add(x));cross.forEach(x=>stats.BPair.add(x));
  stats.maximumBPair.add(Math.max(...cross));stats.minimumBPair.add(Math.min(...cross));
  stats.BTriple.add(n(x=>(x&7)===7));stats.repeatAoccursInNumberOfB.add(pc(k&7));stats.unionB.add(n(x=>x&7));
  stats.whichRepeatClassesHaveA1.add([i>>3,j>>3].join());
  if(!overlaps[A])overlaps[A]={amount:0,maximumBPair:new Set(),repeatedAInB:new Set()};
  overlaps[A].amount++;overlaps[A].maximumBPair.add(Math.max(...cross));overlaps[A].repeatedAInB.add(pc(k&7));
  groups.set([i>>3,j>>3].join(),(groups.get([i>>3,j>>3].join())||0)+1);
const T=span(24).flatMap(t=>Array(tensor[t]).fill(t));
const cover=t=>((t&7)<<1)|((t>>3)?1:0);
const B=T.filter(t=>(cover(t)&14)===14).length,A1=T.filter(t=>cover(t)===15).length;
function minimal(mask){
 const Y=Array(16).fill(99);Y[0]=0;
 for(const z of T){const C=cover(z),old=Y.slice();for(let i=0;i<16;i++){Y[i|C]=Math.min(Y[i|C],old[i]+1);}}
 return Math.min(...Y.filter((n,j)=>(j&mask)===mask));
}
const mB=minimal(14),mA=minimal(15);
for(const [K,r] of [['laterThree',B],['allFour',A1],['minLaterThree',mB],['minAllFour',mA]])padding[K][r]=(padding[K][r]||0)+1;
padding.profilesWithRepeatedFirstSymbolEligibleForOneFiller+=+T.some(t=>cover(t)===15&&t>>3===2);
padding.profilesWithSingleOccurrenceFirstSymbolEligibleForOneFiller+=+T.some(t=>cover(t)===15&&t>>3===1);
const g=padding.profilesByFirstOverlap[A]??{laterThree:{},allFour:{}};
g.laterThree[B]=(g.laterThree[B]||0)+1;g.allFour[A1]=(g.allFour[A1]||0)+1;padding.profilesByFirstOverlap[A]=g;
 }
 function enter(i,j,k){
  const dims=add(add(add([0,0,0,0],i,3),j,2),k&7,1);
  if(dims.some((x,r)=>x>target[r]))return;
  const avail=vals.filter(a=>a!==i&&a!==j);
  function dfs(g,left,C){
   if(!left){if(C.every((x,r)=>x===target[r]))sample(i,j,k);return;}
   if(C.some((x,r)=>x>target[r]||x+left<target[r]))return;
   for(let t=g;t<=avail.length-left;t++){
    const u=avail[t];tensor[u]=1;dfs(t+1,left-1,add(C,u,1));tensor[u]=0;
   }
  }
  tensor[i]=3;tensor[j]=2;tensor[k]=1;
  dfs(0,5,dims);
  tensor[i]=tensor[j]=tensor[k]=0;
 }
 for(const i of vals)for(const j of vals)if(i!==j)for(const k of span(8).map(x=>x+16))enter(i,j,k);
 if(disjointBad)throw Error('disjoint anonymous type impossible');
 const a=x=>[...x].sort((b,c)=>b-c);
 return {raw,rigid,disjointBad,padding,stats:Object.fromEntries(Object.entries(stats).filter(([k])=>k!=='whichRepeatClassesHaveA1').map(([k,v])=>[k,a(v)])),groups:[...groups.entries()].sort(),overlaps:Object.fromEntries(Object.entries(overlaps).map(([k,x])=>[k,{amount:x.amount,maximumBPair:a(x.maximumBPair),repeatedAInB:a(x.repeatedAInB)}]))};
}

function run([prev,olf,fix,strict]){
 const V=exposureAudit(prev,olf),D=profiles(),marks=D.padding;
 if(fix.C755.profileTableCountsBeforeAndAfterSymmetryFilter[1]!==D.rigid||strict.C757.oldLiteralAndOneSubstitutionAndAnagramMatchesAllZero!==true)throw Error('prior alignment');
 if(D.rigid!==1110||marks.minAllFour[1]!==276||marks.minAllFour[2]!==834||marks.minLaterThree[1]!==576||marks.minLaterThree[2]!==534||V.C769.feasibleMarkedAllocations!==840)throw Error('subset count mismatch '+V.C769.feasibleMarkedAllocations);
 return {...V,C772:{oneDeletedSourceSymbolWouldNeedToOccurInEachMatchedLabelSinceTheOldExactLabelHasNoMatch:true,removeAllOccurrencesOnlyFromTheLabelNotFromTheTarget:true,bodyAndLetterOrderStayFixed:true},
 C773:{commonSingleMarkerOptionsByAnonymousProfileCounts:{BOnly:marks.laterThree,allFour:marks.allFour},profilesWithRepeatedFirstSlotCandidate:marks.profilesWithRepeatedFirstSymbolEligibleForOneFiller,profilesWithSingletonFirstSlotCandidate:marks.profilesWithSingleOccurrenceFirstSymbolEligibleForOneFiller},
 C774:{minimumDistinctDeletionTypesToTouchEachWordInRelaxedProfileModel:{BOnly:marks.minLaterThree,allFour:marks.minAllFour},firstAndBUnionShareExactlyOneBranch:marks.profilesByFirstOverlap["1"],necessaryCoverageNotProofOfAnyDifferentWordMatch:true},
 C775:{originalBSingleWordsLength:5,ifOneCommonMarkerThenEachBLength:4,firstWordIfSingleOrRepeatedMarkerLeavesLength:[4,3],actualDeletionMatchingReexecuted:false},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab","959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab","7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74","b23646df3a1dcc145bbae876e73f0d3a53804c2b2a2ad2b5d4e14386a478a080","e35a74a7f48551be11ee3b26746bf2d8ed0900ee883780b613f67b9d02e27973","0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866"];
if(process.argv.length!==9)throw Error('pass seven pinned archive files');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return [1,3].includes(i)?t:JSON.parse(t);});
function orderAudit(input){
const [old,method,lex,lexMethod,count,shape,anchors]=input;
const p='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d';
function canon(m){const a=m.indexOf('function canonical(lines)'); const b=m.indexOf('\n',a);return m.slice(a,b);}
if(canon(method)!==canon(lexMethod)||!method.includes(p)||!lexMethod.includes(p))throw Error('not same canonical record scope');
const cohort=old.c379,order=old.c380;
if(cohort.commonLabels!==6||order.one.trigram[0]!==4||order.multi.trigram[0]!==4||lex.c385.labelCount!==4||shape.C744.orderedLocalRepetitionSignaturePattern.join()!=='A,B,B,B'||anchors.c402.active!==11||anchors.c402.groups!==8||anchors.c402.nontrivialGroups.join()!=='2,3')throw Error('scope mismatch');
const rows=count.c486AnonymousCountConstraints.jointLengthProfiles.filter(v=>v.lengths[0].some(x=>v.lengths[0].filter(y=>x===y).length>=3));
if(rows.length!==1||rows[0].lengths[0].join()!=='5,5,5,5'||rows[0].lengths[1].join()!=='3,4,4,6')throw Error('length profile');
const sum=x=>x.reduce((a,b)=>a+b,0), fac=n=>n<=1?1:n*fac(n-1);
function* partitions(n,min=1,p=[]){
 if(n===0){yield p;return;}
 for(let k=min;k<=n;k++)yield*partitions(n-k,k,[...p,k]);
}
const shapeSet=n=>[...partitions(n)].map(v=>({pattern:[...v].reverse(),permutations:fac(n)/v.reduce((x,y)=>x*fac(y),1)}));
const ties=[];
for(const a of shapeSet(5))for(const b of shapeSet(5))if(a.permutations+3*b.permutations===order.one.trigram[3])ties.push([a,b]);
const small=shapeSet(4), multi=[];
for(const a of shapeSet(3))for(const [i,b] of small.entries())for(const c of small.slice(i))for(const d of shapeSet(6))if(sum([a,b,c,d].map(x=>x.permutations))===order.multi.trigram[3])multi.push([a,b,c,d]);
if(ties.length!==1||multi.length!==1||ties[0].map(x=>x.permutations).join()!=='60,120'||multi[0].map(x=>x.permutations).sort((a,b)=>a-b).join()!=='6,12,24,360')throw Error('wrong frequency structure');
const C750={sameCanonicalHistoricalRecordProjection:true,earlierCohortAuditKeepsSameSixSharedNumberAndSpellingPairsUnderTheComparedNormalizations:true,fourSingleWordLengths:rows[0].lengths[0],fourMultiWordComponentLengthMultiset:rows[0].lengths[1]};
const C751={singleWordShapesInFrozenRelativeOrder:[ties[0][0].pattern,...[1,2,3].map(()=>ties[0][1].pattern)],distinctWithinWordPermutations:[60,120,120,120],actualCharacterIdentitiesUnknown:true};
const C752={multiWordComponentLengthAndRepetitionStructure:multi[0].map(x=>({length:sum(x.pattern),...x})),componentsNotAssignedToEntriesOrInternalOrder:true};
const C753={allEightLocalPatternsDistinctSymbolsOnly:5,allEightLocalPatternsWithExactlyOneDouble:3,selectedOldJointLengthProfileAnonymousCountVectors:rows[0].distinctCountVectors,notAnOriginalSourceReconstruction:true};
return {C750,C751,C752,C753};
}
function profiles(){
 const span=n=>Array.from({length:n},(_,i)=>i),pc=x=>{let q=0;while(x){q+=x&1;x>>=1;}return q;};
 const vals=[...span(7).map(i=>i+1),...span(8).map(i=>i+8)];
 const permBit=[ [0,2,1],[1,0,2],[2,1,0],[1,2,0],[2,0,1] ];
 const pp=permBit.map(P=>span(24).map(i=>(i&24)|P.reduce((a,j,k)=>a|(((i>>j)&1)<<k),0)));
 const stats={AwithUnionB:new Set(),AwithEachB:new Set(),BPair:new Set(),maximumBPair:new Set(),minimumBPair:new Set(),BTriple:new Set(),sumA_B:new Set(),sumB_B:new Set(),nonemptyBPairs:new Set(),repeatAoccursInNumberOfB:new Set(),unionB:new Set(),whichRepeatClassesHaveA1:new Set()};
 const overlaps={};let raw=0,rigid=0,groups=new Map(),disjointBad=0;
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
  stats.BTriple.add(n(x=>(x&7)===7));stats.sumA_B.add(bs.reduce((a,b)=>a+b,0));stats.sumB_B.add(cross.reduce((a,b)=>a+b,0));stats.nonemptyBPairs.add(cross.filter(x=>x>0).length);stats.repeatAoccursInNumberOfB.add(pc(k&7));stats.unionB.add(n(x=>x&7));
  stats.whichRepeatClassesHaveA1.add([i>>3,j>>3].join());
  if(!overlaps[A])overlaps[A]={amount:0,maximumBPair:new Set(),repeatedAInB:new Set(),pairOverlapTriples:new Set(),tripleOverlap:new Set()};
  overlaps[A].amount++;overlaps[A].maximumBPair.add(Math.max(...cross));overlaps[A].repeatedAInB.add(pc(k&7));overlaps[A].pairOverlapTriples.add([...cross].sort((b,c)=>b-c).join());overlaps[A].tripleOverlap.add(n(x=>(x&7)===7));
  groups.set([i>>3,j>>3].join(),(groups.get([i>>3,j>>3].join())||0)+1);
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
 return {raw,rigid,disjointBad,stats:Object.fromEntries(Object.entries(stats).filter(([k])=>k!=='whichRepeatClassesHaveA1').map(([k,v])=>[k,a(v)])),groups:[...groups.entries()].sort(),overlaps:Object.fromEntries(Object.entries(overlaps).map(([k,x])=>[k,{amount:x.amount,maximumBPair:a(x.maximumBPair),repeatedAInB:a(x.repeatedAInB),pairOverlapTriples:[...x.pairOverlapTriples].sort(),tripleOverlap:a(x.tripleOverlap)}]))};
}
function run(input){
 const base=orderAudit(input),P=profiles();
 if(P.raw!==1200||P.rigid!==1110||P.stats.AwithUnionB.join()!=='1,2,3,4'||P.overlaps[1].amount!==6||P.overlaps[1].repeatedAInB.join()!=='2'||P.overlaps[1].pairOverlapTriples.join()!=='2,3,3'||P.overlaps[1].tripleOverlap.join()!=='1')throw Error('anonymous profile crosscheck');
 return {...base,C754:{mustBeAtLeastOneSharedEncodedCharacterBetweenFirstSlotAndUnionOfOtherThree:true,disjointWouldForceBOutsideSevenCharactersIntoSixDistinctProfilesWithOneRepeatedClass:true,maximumBOccurrencesIfDisjoint:14,actualFixedTotalBOccurrences:15,noNontrivialSlotSelfSymmetryNeededForThisLowerBound:true},C755:{anonymousProfileConditions:'column multiplicity patterns, total active 11, joint class sizes 3/2/1x6, and no equivalent position permutation',profileTableCountsBeforeAndAfterSymmetryFilter:[P.raw,P.rigid],unlabeledUnderLastThreeSlotOrder:185,abstractRangesAndCounts:P,notReconstructedRealSourceProfile:true},C756:{ifExactlyOneSharedCharacterThenMustBeTheRepeatedCharacterFromFirstSlot:true,ifExactlyOneSharedItAppearsInNumberOfLaterSlots:2,laterPairOverlapSizesSortedInThatCase:[2,3,3],laterTripleCommonSizeInThatCase:1,actualCountOfSharedCharactersNotKnown:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));

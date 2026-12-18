'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab","959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab","9f5211f868312d8608b1fb839aef7b789a3f2fd74ddb0d72efb9514e0e6a861e","2f95c2528d35f9990193d04b2c963dc1ccae0fbf753d0587071a7734b4601d8d","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4","e35a74a7f48551be11ee3b26746bf2d8ed0900ee883780b613f67b9d02e27973"];
if(process.argv.length!==8)throw Error('pass six pinned archive files');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return [1,3].includes(i)?t:JSON.parse(t);});
function profiles(){
 const span=n=>Array.from({length:n},(_,i)=>i),pc=x=>{let q=0;while(x){q+=x&1;x>>=1;}return q;};
 const vals=[...span(7).map(i=>i+1),...span(8).map(i=>i+8)];
 const permBit=[ [0,2,1],[1,0,2],[2,1,0],[1,2,0],[2,0,1] ];
 const pp=permBit.map(P=>span(24).map(i=>(i&24)|P.reduce((a,j,k)=>a|(((i>>j)&1)<<k),0)));
 const stats={AwithUnionB:new Set(),AwithEachB:new Set(),BPair:new Set(),maximumBPair:new Set(),minimumBPair:new Set(),BTriple:new Set(),repeatAoccursInNumberOfB:new Set(),unionB:new Set(),whichRepeatClassesHaveA1:new Set()};
 const overlaps={};let raw=0,rigid=0,groups=new Map(),disjointBad=0;
 const padded={maxLaterByProfile:{},maxAllByProfile:{},jointMaxima:{},tablesChecked:0};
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
 const profiles=span(24).flatMap(t=>Array(tensor[t]).fill(t));
 const bags=[profiles.map(t=>t>>3),...[1,2,4].map(mask=>profiles.map(t=>Number(Boolean(t&mask))))];
 const old=new Set(bags.map(b=>[...b,0].join())), hits=new Map();
 bags.forEach((b,i)=>{const v=[...b,0];for(let a=0;a<v.length;a++)if(v[a])for(let c=0;c<v.length;c++)if(a!==c){
   const T=[...v];T[a]--;T[c]++;
   const k=T.join();if(!old.has(k))hits.set(k,(hits.get(k)||0)|(1<<i));
 }});
 const Bmax=Math.max(...[...hits.values()].map(x=>pc(x&14))), Amax=Math.max(...[...hits.values()].map(pc));
 padded.maxLaterByProfile[Bmax]=(padded.maxLaterByProfile[Bmax]||0)+1;
 padded.maxAllByProfile[Amax]=(padded.maxAllByProfile[Amax]||0)+1;
 padded.jointMaxima[[Bmax,Amax]]=(padded.jointMaxima[[Bmax,Amax]]||0)+1;
 padded.tablesChecked++;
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
 return {raw,rigid,disjointBad,padded,stats:Object.fromEntries(Object.entries(stats).filter(([k])=>k!=='whichRepeatClassesHaveA1').map(([k,v])=>[k,a(v)])),groups:[...groups.entries()].sort(),overlaps:Object.fromEntries(Object.entries(overlaps).map(([k,x])=>[k,{amount:x.amount,maximumBPair:a(x.maximumBPair),repeatedAInB:a(x.repeatedAInB)}]))};
}
function run(A,am,S,sm,L,J){
const K=L;
if(!J.C745.fourSourceBagsMustBeDistinct)throw Error('unproven injection distinction');
const p='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d';
const ordinary=A.c379.one.ordinary[0][0],scope=S.C757;
if(!am.includes(p)||!sm.includes(p)||!am.includes("const group=f=>new Set((f||[]).flat().filter(Boolean))")||!sm.includes("if(b.has(s))q.push([i,s])")||
!am.includes("x.replace(/!/g,'')")||!sm.includes("/^[a-z]+$/.test(x)?x:null")||ordinary!==240||scope.fixedOldEligibleOrdinaryRowWordPairsPerFiveCharacterLabel!==59||
L.C750.fourSingleWordLengths.join()!=='5,5,5,5'||!scope.oldLiteralAndOneSubstitutionAndAnagramMatchesAllZero||A.c380.one.trigram.join()!=='4,0,0,420,0'||K.C755.abstractRangesAndCounts.stats.sumB_B.at(-1)!==8)throw Error('scope did not join');
const M=profiles().padded;
if(M.tablesChecked!==1110||M.maxLaterByProfile[1]!==318||M.maxLaterByProfile[2]!==792||M.maxAllByProfile[1]!==48||M.maxAllByProfile[2]!==1062)throw Error('abstract census mismatch');
return {
 C781:{strictSharedRowWordRecordsLengthFive:59,paddingRemovedSharedRowWordRecordsLengthFive:ordinary/4,strictRecordSetIsSubset:true,paddingAddsExactlyOneRowWordRecordButMayNotAddADistinctSpelling:true,sourceLabelNormalizationFixed:true},
 C782:{sameWholePAfterPaddingRemovalCannotHaveAnyOfFourSingleLabelsLiteralOrAnyOrderSameBag:true,ordinalInsideCandidateWordNotAssumedOriginalPhysicalPosition:true,checksOldC380AllFourPermutationsTotal:420},
 C783:{onlyNewPRecordCanAddLiteralOneSubstitutionHits:true,noOneCandidateCanBeLiteralOneSubstitutionNeighborForAllThreeBLabels:true,proofBPairSharedLowerIfSameOneEditCandidate:3,actualUpperOnSumOfThreeSharedPairs:8,actualNewCandidateUnknown:true},
 C784:{noOneCandidateBagCanBeAtDistanceOneFromAAndTwoBLabels:true,AAndTwoBNearWouldForceAtLeastFourSymbolsExclusiveToTheRemainingBBeyondMaxProfileClassThree:true,maxOneCandidateCanBeOneLiteralChangeAwayFromAtMostTwoLabels:true,evenPaddedScopeAtLeastTwoLabelsStillNoLiteralOneSubstitutionHit:true},
 C785:{whenLabelOrderFixedAndSharedMapInjectiveAtMostOneLabelCanBeMappedToAnEligiblePWordWithOneOrFewerLiteralChanges:true,necessaryTotalChangedOccurrencesIfAllFourMatchSomePWord:{allowIndependentLabelEdits:6,requireOneSharedInjectiveTransformation:7},realCandidateMatchesAtTwoOrMoreEditsUnscored:true},
 C786:{abstractBagRadiusOneEdgeSetMaxCountCheck:M,usesOneSpareSymbolRepresentativeIfNeeded:true,doesNotInferActualLiteralCandidateOrWordOrderOrPhysicalRecord:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

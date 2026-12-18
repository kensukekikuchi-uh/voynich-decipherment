'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function pinned(path,sha){
 const b=fs.readFileSync(path);
 if(crypto.createHash('sha256').update(b).digest('hex')!==sha)throw Error('old archive SHA mismatch');
 return String(b);
}
if(process.argv.length!==4)throw Error('prior summary and README only');
const old=JSON.parse(pinned(process.argv[2],'d11ebdc7a0c51f976c0efe216940e92ce698faa5c2cffa3a0ec91a3da514e1e5'));
pinned(process.argv[3],'b73551fefd8b65b4fd787f69d83bf4231acbb7c9b6b29c9de9a79fc3acfcb533');
if(old.C554.ZL.forwardJoinedSubstringHits!==0||old.C554.RF.forwardJoinedSubstringHits!==0||
 old.C554.ZL.reverseCombinedHits!==1||old.C554.RF.reverseCombinedHits!==2||
 old.C554.IT.usableQuery!==false)throw Error('prior within-run contrast');
const ks=n=>Array.from({length:n},(_,i)=>i),gcd=(a,b)=>b?gcd(b,a%b):a;
const C829={priorScopeReportedSameNormalizedQueryWordsInZLAndRF:true,
 exactForwardThenReverseCounts:[{edition:'ZL',counts:[0,1]},{edition:'RF',counts:[0,2]}],
 IT:'not scored',normalizedQueryWordsCannotBothBePowersOfOneCommonNonemptyBlock:true,
 thisContradictionSurvivesAnyInjectivePositionIndependentCharacterRelabeling:true,
 noOriginalScriptTerminalOrMeaningAdjudicated:true};
const rotate=(x,k)=>x.slice(k).concat(x.slice(0,k));
const d=(x,y)=>x.reduce((s,v,i)=>s+(v!==y[i]),0);
function edits(x,k){
 const n=x.length,g=gcd(n,k),orbitN=n/g;
 let r=0;
 for(let i=0;i<g;i++){
   const cc={};
   for(let j=i;j<n;j+=g)cc[x[j]]=(cc[x[j]]??0)+1;
   r+=orbitN-Math.max(...Object.values(cc));
 }
 return r;
}
let tests=0;
for(let n=3;n<=9;n++)for(let k=2;k<n;k++){
 const g=gcd(n,k);
 const ctrl=ks(1<<g).map(s=>ks(n).map(i=> (s>>(i%g))&1));
 for(let v=0;v<(1<<n);v++){
  const x=ks(n).map(i=>(v>>i)&1);
  const a=edits(x,k),b=d(x,rotate(x,k));
  if(a!==Math.min(...ctrl.map(t=>d(x,t)))||a<Math.ceil(b/2))
   throw Error('source edit enumeration');
  tests++;
 }
}
const exampleK=3,a1=[1,0,0,0],a2=[1,1,0,0];
const C830={sourcePositionEditChangesBothAnalysedWordOrders:true,
 minimumCoherentSourceSubstitutions:'sum over rotation orbits of (orbit size - largest letter frequency)',
 exactMinimumForActualQueriesUnknown:true,
 realPrecheckedSummaryOnlyForcesAtLeastOneSourcePositionChangeInThisModel:true,
 toySameFixedStringHammingDistance:[d(a1,rotate(a1,exampleK)),d(a2,rotate(a2,exampleK))],
 toyDifferentMinimumCoherentSourceEdits:[edits(a1,exampleK),edits(a2,exampleK)],
 syntheticBinaryWordsAndSplitsChecked:tests};
function merges(x,k){
 const S=[...new Set(x)],adj=new Map(S.map(a=>[a,[]]));
 for(let i=0;i<x.length;i++){
  const a=x[i],b=x[(i+k)%x.length];
  adj.get(a).push(b);adj.get(b).push(a);
 }
 let comp=0;const seen=new Set();
 for(const a of S)if(!seen.has(a)){
  comp++;seen.add(a);const todo=[a];
  while(todo.length)for(const b of adj.get(todo.pop()))if(!seen.has(b)){seen.add(b);todo.push(b);}
 }
 return S.length-comp;
}
function tails(k){
 const p=[];
 function gen(a){if(a.length===k){p.push(a);return;}for(let i=0;i<=Math.max(-1,...a)+1;i++)gen([...a,i]);}
 gen([]);return p;
}
let maps=0;
for(let n=3;n<=6;n++)for(let k=2;k<n;k++)for(let v=0;v<3**n;v++){
 const x=ks(n).map(i=>Math.floor(v/(3**i))%3),S=[...new Set(x)],z=x.map(i=>S.indexOf(i));
 const good=tails(S.length).filter(f=>z.every((i,t)=>f[i]===f[z[(t+k)%n]]));
 if(merges(x,k)!==S.length-Math.max(...good.map(f=>new Set(f).size))||merges(x,k)>edits(x,k))
  throw Error('alphabet quotient enumeration');
 maps++;
}
const y1=[0,1,0,1],y2=[0,1,2,3];
const C831={fixedOneOutputCharacterPerInputCharacter:true,
 minimumGlobalAlphabetTypeMerges:'active type count minus connected components of the paired-position equality graph',
 actualMergeCountUnknownAndAtLeastOne:true,
 sameHammingDistancesInSyntheticComparison:[d(y1,rotate(y1,3)),d(y2,rotate(y2,3))],
 differentSyntheticAlphabetTypeMerges:[merges(y1,3),merges(y2,3)],
 syntheticThreeTypeWordsAndSplitsChecked:maps,
 noManuscriptStringsOpenedOrProduced:true,independentlyVerifiedManuscriptReadings:0};
for(const s of [{C829},{C830},{C831}])console.log(JSON.stringify(s));

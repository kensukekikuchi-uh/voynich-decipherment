'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4"];
if(process.argv.length!==5)throw Error('pass three pinned archive files');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===1?t:JSON.parse(t);});
function run(A,M,P){
const e=A.c388,E=A.c386_387.tests.exposure;
 if(E.join()!=='2,0,2,4')throw Error('exposure scope');
if(e.status!=='scored'||e.phrases.length!==2||!M.includes("summary().sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)))")||!M.includes("if(!candidates.has(k))candidates.set(k,b)")||!M.includes("for(const b of candidates.values())")||!M.includes("enumerate(a.m,b.m,x=>{if(mappings>=100000)return;mappings++"))throw Error('old exact mapping counts not pinned');
const byMaps=e.phrases.map(r=>({windows:r[1],bags:r[2],totalMaps:r[3],perBag:r[3]/r[2],activeHits:r[4]}));
if(byMaps.map(x=>[x.windows,x.bags,x.totalMaps,x.perBag,x.activeHits].join()).join(';')!=='17,11,1584,144,0;7,7,42,6,0')throw Error('wrong phrase tally');
const D3=[1,1,1],D4=[1,1,1,1],R4=[2,1,1],R6=[2,1,1,1,1], F={D3,D4,R4,R6};
if(P.C752.multiWordComponentLengthAndRepetitionStructure.map(x=>x.pattern.join()).sort().join(';')!==Object.values(F).map(x=>x.join()).sort().join(';'))throw Error('wrong component shapes');
const ix=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((a,b)=>a+b,0),fact=n=>n<=1?1:n*fact(n-1);
function compute(a,b){
 const A=F[a],B=F[b],forms=new Map();
 function dfs(i,used,p){
  if(i===A.length){
   const q=p.concat(B.flatMap((v,j)=>used.includes(j)?[]:[[0,v]])), m={};
   q.forEach(vector=>{const h=vector.join();m[h]=(m[h]||0)+1;});
   const bins=Object.values(m).sort((a,b)=>b-a),maps=bins.reduce((a,b)=>a*fact(b),1);
   let tag=Object.entries(m).sort((a,b)=>a[0].localeCompare(b[0]));
   forms.set(JSON.stringify(tag),{classes:bins,maps,sharedSymbols:q.filter(([x,y])=>x&&y).length,distinctSymbols:q.length});
   return;
  }
  dfs(i+1,used,[...p,[A[i],0]]);
  for(const j of ix(B.length))if(!used.includes(j))dfs(i+1,[...used,j],[...p,[A[i],B[j]]]);
 }
 dfs(0,[],[]);
 const V=[...forms.values()];
 const makes=M=>V.filter(r=>r.maps===M).map(({classes,sharedSymbols,distinctSymbols})=>({classes,sharedSymbols,distinctSymbols}));
 return {typePair:[a,b],numberOfAnonymousCountProfileTables:V.length,factorsPossible:[...new Set(V.map(x=>x.maps))].sort((a,b)=>a-b),factor144:makes(144),factor6:makes(6)};
}
const all=[],names=Object.keys(F);
for(const i of ix(4))for(let j=i+1;j<4;j++)all.push(compute(names[i],names[j]));
const partitions=[];
for(const T of all)if(T.factor144.length){
 for(const L of all)if(L.factor6.length&&new Set([...T.typePair,...L.typePair]).size===4){
  partitions.push({higherMapsTypes:T.typePair,lowerMapsTypes:L.typePair,higherMapsSharedSymbols:[...new Set(T.factor144.map(x=>x.sharedSymbols))].sort((a,b)=>a-b),lowerMapsSharedSymbols:[...new Set(L.factor6.map(x=>x.sharedSymbols))].sort((a,b)=>a-b),higherMapsTotalCharacters:sum(T.typePair.map(k=>sum(F[k]))),lowerMapsTotalCharacters:sum(L.typePair.map(k=>sum(F[k])))});
 }
}
if(partitions.length!==2||partitions.some(x=>!x.higherMapsTypes.includes('D3')||!x.lowerMapsTypes.includes('R4')||x.higherMapsSharedSymbols.join()!=='0'))throw Error('unexpected division');
const W=[[0,1,2],[3,4,5,6],[7,7,8,9],[10,10,9,11,12,13]];
const exposureExamples=[[0,3,8,11],[0,10,11]].map(U=>{
 const miss=W.map(w=>w.filter(x=>U.includes(x)).length),pos=miss.reduce((a,b)=>a+b,0);
 if(pos!==4||miss[0]+miss[1]===0||miss[2]+miss[3]===0)throw Error('artificial exposure');
 return {novelOccurrencesPerComponent:miss,fullyCoveredComponentSlots:miss.filter(x=>x===0).length,lettersActuallyUsedFromTheActiveAlphabet:14-U.length};
});
return {C764:{phraseOnlyCountsAtDistinctKnownReferenceBags:byMaps,rowsNotOriginalEntryOrder:true,allUnorderedComponentPairs:all},C765:{allowedComponentPairingsAtTwoObservedFactors:partitions,threeCharacterComponentMustBeInHigherMapsGroup:true,repeatedCharacterFourComponentMustBeInLowerMapsGroup:true},C766:{higherMapsComponentSymbolSetsDisjoint:true,lowerMapsComponentsShareOneOrTwoSymbols:true,relativeOrderOfComponentsOrActualCharacterIdentitiesNotInferred:true},C767:{eachPhraseHasDistinctLocalShapesAcrossItsTwoSlots:true,eitherOrientationOfBothPhrasesUsesDifferentOrderedLocalShapeGates:true,newPositionalOrFullKeyMatchesChecked:0},C768:{earlierActiveKeysWithExtensionEvenForOnePhrase:[0,0],oldUnexposedSourceOccurrencesAcrossBoth:E[3],fullyCoveredComponentSlotCountBoundsFromThoseMargins:[0,2],artificialEndpointExamples:exposureExamples,noNewComponentOrWholePhraseAnswers:0,structureDoesNotResolveUnexposedGlyphValuesOrIndependentlyKnownText:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

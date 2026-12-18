'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["1d1ff9be89023ac00da60cdea23d5697137a382221f5a543410fbadd0088e8a1","be79898d17a17533090966c601d68ebe82cbe6c3566754f4c93c11b24dded199"];
if(process.argv.length!==4)throw Error('pass C678–681 frozen result and method');
const prior=JSON.parse(process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('old dossier drift');return b.toString('utf8')})[0]);
const len=(w)=>w.map(x=>x.length).join(':');
const all=w=>Array.from(w.join(''));
function orbit(w){
 const t=new Map();return all(w).map(x=>{if(!t.has(x))t.set(x,t.size);return t.get(x)}).join(',');
}
function countVectors(w){
 const t=new Map();
 for(const [j,row] of w.entries())for(const c of row){
  if(!t.has(c))t.set(c,Array(w.length).fill(0));
  t.get(c)[j]++;
 }
 return [...t.values()].map(x=>x.join(':')).sort();
}
const fact=n=>Array.from({length:n},(_,i)=>i+1).reduce((a,b)=>a*b,1);
function pred(A,B){
 if(len(A)!==len(B))return [0,0];
 const X=countVectors(A),Y=countVectors(B), key=orbit(A)===orbit(B)?1:0;
 if(X.join(';')!==Y.join(';'))return [key,0];
 const g=new Map();for(const k of X)g.set(k,(g.get(k)??0)+1);
 return [key,[...g.values()].reduce((a,v)=>a*fact(v),1)];
}
function brute(src,tar){
 const srcA=[...new Set(all(src))], tarA=[...new Set(all(tar))], map=new Map();
 if(srcA.length!==tarA.length||len(src)!==len(tar))return [0,0];
 let h=0,j=0;
 function f(i,used){
  if(i===srcA.length){
    const out=src.map(w=>[...w].map(v=>map.get(v)).join(''));
    if(out.every((s,k)=>s===tar[k]))h++;
    const sort=s=>[...s].sort().join('');
    if(out.every((s,k)=>sort(s)===sort(tar[k])))j++;
    return;
  }
  for(const x of tarA)if(!used.has(x)){
    const S=new Set([...used,x]);map.set(srcA[i],x);f(i+1,S);
  }
 }
 f(0,new Set());return [h,j];
}
const synth=[
 [['ab','ac'],['xy','xz']],
 [['ab','ac'],['xy','zx']],
 [['aab','aac'],['xxy','yyz']],
 [['ab','ba'],['yx','xy']],
 [['ab','ba'],['xy','xy']]
];
const count=[0,0,0,0];let seed=701393,witnessNumbers=[];
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed>>>9)%n;}
function word(a,n){return Array.from({length:n},()=>a[rnd(a.length)]).join('')}
const source=['a','b','c'], target=['w','x','y','z'];
for(let i=0;i<1536;i++){
 const [A,B]=i<synth.length?synth[i]:(()=>{
  const A=Array.from({length:2},()=>word(source,1+rnd(4)));
  const B=i%3?A.map(a=>word(target,a.length)):Array.from({length:2},()=>word(target,1+rnd(4)));
  return [A,B];
 })();
 const h=pred(A,B),z=brute(A,B);
 if(String(h)!==String(z)||h[0]>h[1])throw Error('ordered or unordered pair characterization conflict');
 count[0]++;if(h[0])count[1]++;if(h[1])count[2]++;if(h[1]>1)count[3]++;
 if(i<synth.length)witnessNumbers.push(h);
}
const C682={orderedModeNecessaryAndSufficient:'same separately aligned lengths and ordered equality pattern across the concatenated pair',
 perWordShapeAndSharedDistinctSymbolCountDoNotCharacterizeJointOrderedProblem:true};
const C683={unorderedModeNecessaryAndSufficient:'same multiset of nonzero two-slot count profiles, with word divisions retained',
  oneWordSignaturesAndSharedDistinctSymbolCountDoNotCharacterizeJointBagProblem:true};
const C684={candidateOutputPairsAtMostPerEdition:prior.C679.map(x=>[x.edition,x.unconstrainedOrderedPairsOfTypesAtMost]),
 exactlyChosenOrderedPairImpliesAtMostOneActiveMap:true, unorderedActiveMapCountProductOfFactorialsOfRepeatedProfiles:true,
 unknownActiveSymbolsOutsideTwoWordsRemainUntested:true};
const C685={ifBothObservedSourceTokensAbsentUnderIdentityAndTargetPairExactInOrderThenAtLeastTwoSourceOccurrencesMustChange:true,
 ifSourceSymbolSetsDisjointAtLeastTwoActiveSymbolBindingsChangeInOrderedModel:true,
 noSuchIdentityChangeBoundFromOnlyTheObservedOrderedZeroInUnorderedModel:true};
const C686={artificialFixtures:count[0],orderedCompatible:count[1],unorderedCompatible:count[2],
 unorderedMoreThanOneActiveMap:count[3],illustrativePairOrderedThenBagMapCounts:witnessNumbers,
 archivedCrossWordShapeOrCandidateTruthKnown:false};
console.log(JSON.stringify({C682,C683,C684,C685,C686,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

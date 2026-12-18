'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74","8574330dd40e0c472e9b05e3465ee04a9dd01fb317d2e4682d41ce1bde94a156","83a90e0c953fa3deb24ccf5e1bdb766f60cfac20c160eb854d6ebec179d44a35"];
if(process.argv.length!==6)throw Error('usage: pass prior C387 and C415 expected/method pairs');
const v=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('old pinned archive differs');return b});
const [a,,b]=v.map((x,i)=>i%2?null:JSON.parse(x.toString('utf8')));
const E=a.c386_387.tests.exposure,A=b.c415.active;
if(String(E)!=='2,0,2,4'||A!==11||Object.values(b.c415.arms).some(x=>x.inactive!==5))throw Error('wrong frozen exposure counts');
const C547={unscoredStrictHeldPhrases:2,additionalOccurrences:4,maxDistinctNewSymbolsInBothPhrases:4,
 conditionalSameFrozenLAndPAlphabet:true};
const C548={newPSymbolValuesIfBothPhrasesAllSymbolsKnown:[0,4],minimumStillUnexposedInAgreedP:1,
  realWordBagsOrValuesObtained:false};
const C549=Object.fromEntries(Object.entries(b.c415.arms).map(([k,v])=>[k,
 {upperWordCoverageWithFour:[v.budget[4].bestWords,v.agreedWords],upperWindowCoverageWithFour:[v.budget[4].bestWindows,v.agreedWindows],
  remainingWordPositionsLowerBound:v.agreedWords-v.budget[4].bestWords,remainingWindowsLowerBound:v.agreedWindows-v.budget[4].bestWindows}]));
const C550={activeFixedImageClassSizes:[3,2,1,1,1,1,1,1],inactive:5,
 exposureDistinguishingObligations:{inactivePresence:5,inactivePairs:10,permutableActivePairs:4,total:19},
 requiredSeparateProvenanceGroupsPerObligationForKnownOneErasure:2,
 initialBagTruthFixedOutsideErasureScope:true};
const sum=x=>x.reduce((s,t)=>s+t,0), pop=x=>x.toString(2).replace(/0/g,'').length;
const direct=[[1,2,3,4,5],[0,1,2],[0,1]], length=sum(direct.flat());
const nonrepeating=[[1,2,4,3,5],[0,2,4],[0,1]];
const lengths=Array.from({length:3},(_,i)=>sum(nonrepeating.flat().map(z=>+(Boolean(z&(1<<i))))));
if(length!==19||String(lengths)!=='4,3,3')throw Error('invalid artificial optimum');
const C551={repeatAllowedSingleQueryMinimumLength:length,withoutRepeatsMinimumExactQueries:3,
 minTotalGlyphOccurrencesInThreeExactQueries:sum(lengths),attainingQueryLengths:lengths,
 minMaxQueryLengthAtTotalMinimum:Math.max(...lengths)};
const parity4=Array.from({length:16},(_,i)=>i).filter(x=>pop(x)%2===0);
const kernel6=Array.from({length:64},(_,i)=>i).filter(x=>[1,2,3,4,5,6].reduce((s,c,j)=>x&(1<<j)?s^c:s,0)===0);
function distance(code){return Math.min(...code.flatMap((x,i)=>code.slice(i+1).map(y=>pop(x^y))))}
for(const [m,r] of [[parity4,2],[kernel6,3]])if(!m.includes(0)||m.length!==8||distance(m)!==r)throw Error('artificial profile code mismatch');
const C552={noRepeatsMinimumQueries:{exact:3,oneKnownErasure:4,oneUnknownWrongResponse:6},
 witnesses:[{length:4,profiles:parity4.length,distance:distance(parity4)},{length:6,profiles:kernel6.length,distance:distance(kernel6)}],
 whollyArtificialQueriesNotActualWords:true};

function checkBlockDistances(){
 let state=0x53a79;function rand(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state>>>8)%n}
 const maps=[];
 for(const early of [[0,1,2],[1,0,2]])for(const m of [3,4,5])for(const n of [3,4,5])if(m!==n)maps.push([...early,m,n]);
 for(let t=0;t<300;t++){
   const G=1+rand(5),R=1+rand(10),rows=Array.from({length:R},()=>[rand(G),Array.from({length:5},()=>rand(3))]);
   const support=test=>new Set(rows.filter(x=>test(x[1])).map(x=>x[0])).size;
   const formula=Math.min(support(r=>r[3]>0),support(r=>r[4]>0),support(r=>r[3]!==r[4]),support(r=>r[0]!==r[1]));
   const responses=maps.map(k=>rows.map(([,r])=>{const v=Array(6).fill(0);k.forEach((p,j)=>{v[p]=r[j]});return v.join(',')}));
   let actual=G;
   for(const [i,a] of responses.entries())for(const b of responses.slice(i+1)){
      const dist=new Set(rows.flatMap(([g],j)=>a[j]!==b[j]?[g]:[])).size;actual=Math.min(actual,dist);
   }
   if(formula!==actual)throw Error('group distance mismatch');
 }
 return {cases:300,mapsPerCase:maps.length,unknownOneBlockErrorMinSupport:3,knownOneBlockErasureMinSupport:2};
}
const C553=checkBlockDistances();
console.log(JSON.stringify({C547,C548,C549,C550,C551,C552,C553,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

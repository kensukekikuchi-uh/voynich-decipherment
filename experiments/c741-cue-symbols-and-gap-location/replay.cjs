'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["5433cc5813243235b921e23b167a87fb8384ec06fc64e9c5d9265e8ae87c29b1","75dd696fa627145a3571f798bd5b1940860b3c0902fa1c95979a41c68af440d7"];
if(process.argv.length!==4)throw Error('pass two pinned aggregates');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run(archive,prior){
const R=archive.c433.f68r1.arms.strict,S=archive.c433.f68r2.arms.strict;
const ids=n=>Array.from({length:n},(_,i)=>i),s=a=>a.reduce((x,y)=>x+y,0);
if(R.internalGaps!==30||R.editorialCuts!==4||R.agreedWords!==5||R.chunks!==1||R.B1.join()!=='3,1,1,25'||R.B2.join()!=='2,1,2,25'||S.B1.join()!=='1,7,4,53'||S.B1.join()!==S.B2.join()||s(S.A1.slice(0,2))||s(R.A1.slice(0,2))||!prior.C739.sameR1SingleDifferenceGapAcrossModesInEditorialCoordinates)throw Error('scope not frozen');
function scores(words,A,B){
 const p=words.join(''), C=new Set();let v=0;for(const w of words.slice(0,-1)){v+=w.length;C.add(v);}
 const q={A1:[0,0,0,0],A2:[0,0,0,0],B1:[0,0,0,0],B2:[0,0,0,0]},only=[];
 for(let i=1;i<p.length;i++){
  const a=p[i]===A[0],b=p[i]===B[0],aa=p.slice(i,i+2)===A,bb=p.slice(i,i+2)===B,c=C.has(i);
  const f=(x,t)=>q[x][t?(c?0:1):(c?2:3)]++;
  f('A1',a);f('A2',aa);f('B1',b);f('B2',bb);
  if(b&&!bb)only.push(i);
 }
 return {q,only,characterCount:p.length,cutOffsets:[...C]};
}
const ordinal=[];
for(const i of ids(4)){
 const n=i+1, got=[];
 for(const x of ids(12)){
  const cut=4*n+x,L=Array(5).fill(4);L[0]+=x;L[n]+=11-x;
  const starts=['xy','xy','z'];starts.splice(i,0,'xz');
  const W=['zxy'+'z'.repeat(L[0]-3),...starts.map((p,j)=>p+'z'.repeat(L[j+1]-p.length))];
  const a=scores(W,'uv','xy');
  if(a.characterCount!==31||a.cutOffsets[i]!==cut||a.only.join()!==String(cut)||Object.entries(a.q).some(([k,h])=>h.join()!==R[k].join()))throw Error('position witness');
  got.push(cut);
 }
 ordinal.push({ordinal:n,possibleRelativeOffsetsUnderLocalMargins:[got[0],got[got.length-1]],syntheticCompatiblePlacements:got.length});
}
const testN=10;
let exhaust=0,positives=0;
for(const j of ids(testN+1))for(const b of ids(1<<j)){
 const x=ids(j).map(i=>(b>>i)&1?'x':'z').join('');const p=scores([x],'uv','xx');
 exhaust++;if(s(p.q.B2.slice(0,2))){positives++;if(!p.only.length)throw Error('repeat clue theorem');}
}
return {C741:{scoredCueBRequiresTwoDistinctRecordedSymbols:true,independentReasonFromR2:'a same-symbol cue run with any positive entails one additional one-symbol-only scored gap at its final character',independentReasonFromR1:'three consecutive positive positions cannot include two four-or-more-character-separated cuts',AfirstAndBothBSymbolsAreThreeDistinctRecordedSymbols:true,secondBSymbolMinimumScoredOccurrencesByPanel:[R.B2[0]+R.B2[1],S.B2[0]+S.B2[1]],firstBSymbolExactScoredOccurrencesByPanel:[R.B1[0]+R.B1[1],S.B1[0]+S.B1[1]],actualSymbolIdentityOrValueRecovered:false,repeatRuleArtificialChecks:{exhaust,positives}},C742:{fourOrdinalCutsCanAllBeTheUniqueDifferenceWithSameGapScores:true,byOrdinal:ordinal,unionRelativeOffsetBounds:[4,27],syntheticOnlyDoesNotRefitCueOrReproduceUnmodeledRoleAndRowCounts:true},C743:{knownSameEditorialGapAcrossModesButNotLocatedByAggregate:true,registrationWouldNeedOriginalAgreedRunAndCutOffsetUnderFrozenRules:true,physicalOrSemanticTruthJudgments:0},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

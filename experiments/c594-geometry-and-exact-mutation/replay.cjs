'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["779fbc6be6087f0e49566f20ea9cdd2cc8af00f260d563df128a45c6ed47f504","f2b0924f4452370a493a2382b1fc39b5adcd0a4587f700fd419824a12522226a","cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60","dd8f09cf309dcd25625d2da73e5d98e769059a5dd44613587c8a7e6e402f5f68","25ad18116c6eb8871d982a702efada4e46a67617d3424c2463951fc6aec3a196"];
if(process.argv.length!==7)throw Error('pass C395–397 aggregate and replay, C247–248 aggregate and README, then C319–321 README');
const archived=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior archived input drift');return b.toString('utf8')});
const old=JSON.parse(archived[0]);
const N=old.c396.rawWindows[0], out=old.c396.results, range=v=>[Math.min(...v),Math.max(...v)];
function transitions(scope){
 const [A,B]=['contiguous','spaced'].map(k=>scope[k].uniqueSameOtherBoth), res=[];
 if(A.reduce((x,y)=>x+y,0)!==N||B.reduce((x,y)=>x+y,0)!==N)throw Error('different known true positions');
 for(let s=0;s<=A[1];s++)for(let o=0;o<=A[2];o++){
   const toS=B[1]-A[1]+s,toO=B[2]-A[2]+o,toBoth=A[0]-B[0]-toS-toO;
   if([toS,toO,toBoth].some(n=>n<0)||A[3]+s+o+toBoth!==B[3])continue;
   res.push([toS,toO,toBoth,s,o]);
 }
 if(!res.length)throw Error('no monotone transition table');
 return res;
}
const t=transitions(out.incidence),u=transitions(out.length), int=out.incidence, len=out.length;
const dn=q=>q.contiguous.uniqueSameOtherBoth[0]-q.spaced.uniqueSameOtherBoth[0];
const C594={sameTruePositionsAcrossGeometries:N,originalAndEnlargedCandidateWindowCounts:old.c396.rawWindows,
 formerlyUniqueNowAmbiguousForIncidence:dn(int), formerlyUniqueNowAmbiguousForLengths:dn(len),
 incidenceTransitionsForFormerlyUniqueToSameChapterOnlyOtherChapterOnlyBoth:t.map(x=>x.slice(0,3)),
 lengthTransitionsForFormerlyUniqueToSameChapterOnlyOtherChapterOnlyBothBounds:[0,1,2].map(i=>range(u.map(x=>x[i]))),
 newAmbiguityIncludesOtherChapterIncidence:range(t.map(x=>x[1]+x[2])),
 newAmbiguityIncludesOtherChapterLengths:range(u.map(x=>x[1]+x[2])),
 previouslyOtherChapterOnlyGainingSameChapterCompetitionLength:range(u.map(x=>x[4])),
 lengthsLosingUniquenessButRemainingUniqueUnderIncidenceInEnlargedUniverseBounds:[dn(len)-dn(int),dn(len)]};
function nonzero(x){return x.some(v=>v!==0)}
function signature(x){return x.filter(nonzero).map(v=>v.join(',')).sort().join(';')}
function eq(x,y){return x.every((n,j)=>n===y[j])}
let tested=0, fixtures=0, keepCount=0, renameCount=0, swapCount=0, designed=0;
function verify(M){
 if([0,1,2,3].some(j=>M.every(x=>x[j]===0)))return;
 const old=signature(M), m=M.length;fixtures++;
 let renames=0, swaps=0, occSingletons=0;
 for(const x of M)if(x.reduce((a,b)=>a+b,0)===1)occSingletons++;
 const unused=M.filter(x=>!nonzero(x)).length;
 for(let a=0;a<m;a++)for(let j=0;j<4;j++)if(M[a][j]){
  const u=M[a], reduced=u.map((n,k)=>n-(k===j?1:0));
  for(let b=0;b<m;b++)if(a!==b){
   const v=M[b], actual=M.map((row,i)=>i===a?reduced:i===b?row.map((n,k)=>n+(k===j?1:0)):row);
   const rule1=!nonzero(v)&&!nonzero(reduced),rule2=nonzero(v)&&eq(reduced,v), keep=signature(actual)===old;
   const times=u[j];tested+=times;if(keep)keepCount+=times;
   if(rule1)renames+=times;if(rule2)swaps+=times;
   if((rule1||rule2)!==keep)throw Error('symbol vector claim failed exhaustive comparison');
  }
 }
 if(renames!==occSingletons*unused)throw Error('singleton-rename closed form failed');
 renameCount+=renames;swapCount+=swaps;
}
for(let i=0;i<65536;i++){
 const X=Array.from({length:5},(_,s)=>Array.from({length:4},(_,j)=>s===4?0:(i>>(4*s+j))&1));
 verify(X);
}
for(const X of [
 [[5,2,1,6],[4,2,1,6],[0,0,0,0],[0,5,2,1]],
 [[1,0,0,0],[1,1,1,2],[1,1,1,1],[0,0,0,0]],
 [[1,1,1,4],[1,1,1,4],[0,0,0,0],[0,0,0,0]],
 [[4,0,0,0],[0,4,0,0],[0,0,4,4],[0,0,0,0]]
]){verify(X);designed++}
const C595={retainedMultiSetAfterSingleLetterChangeOnlyIf:['singleton-to-unused-letter-renaming','swap-of-two-used-incidence-vectors-differing-by-one-in-the-edited-slot'],
 syntheticFixtures:fixtures,binaryFixtures:fixtures-designed,additionalCountFixtures:designed,
 syntheticTrialsByCharacterOccurrenceAndReplacement:tested,syntheticExactRetentions:keepCount,
 syntheticSingletonRenames:renameCount,syntheticRowSwaps:swapCount,
 existingLatinPlantedTrials:old.c397.mutations,existingLatinExactRetentionsCombined:old.c397.eligibleExact,
 existingLatinMechanismSplitUnknown:true};
if(keepCount!==renameCount+swapCount)throw Error('overlap between mechanisms');
const prev=JSON.parse(archived[2]), cap=prev[0];
const table=prev[1][0][0], count=table[0].slice(0,4).reduce((a,b)=>a+b,0), offsets=count-1;
if(cap[1]!==0||count!==77||!archived[3].includes('76 different normalized headings')||
 !archived[4].includes('restored some forms based on other versions'))
 throw Error('different chapter order or provenance witness');
const C596={archivedIndependentHistoricalReorderPairsConfirmed:0,
 knownControlChaptersInOneFixedEdition:count,chaptersWithUniqueNormalizedTitleInFixedEdition:count-2,
 illustrativeTwoUnitExchange:{before:['mark-present','mark-absent'],afterAtFirstSlotIfContentFollows:'mark-absent',
  afterAtFirstSlotIfSlotKeepsMark:'mark-present'},exampleIsSynthetic:true};
const C597={oneFixedChapterOrder:true,excludedIdentityOffset:true,numberOfWrongCyclicOffsets:offsets,
 exactImmediateSuccessorNoMatchBeforeFirstTokenDrop:true,
 exactImmediateSuccessorStillNoMatchAfterFirstTokenDrop:true,rules:{}};
for(const [i,r] of table.entries()){
 const w=r[1]+r[2], M=r[4];
 if(w<1||M<w)throw Error('inconsistent off-diagonal pairs');
 C597.rules[i?'relaxedEnding':'exact']={wrongQueryChapterPairs:M,queriesHavingAnyWrongChapter:w,
  wrongOffsetsWithZeroMatchingQueriesBounds:[Math.max(0,offsets-M),offsets-Math.ceil(M/w)],
  uniformDerangementMeanMatchedQueries:[M,offsets],
  uniformDerangementProbabilityAtLeastOneUpperBound:[M,offsets]};
}
C597.zeroOffsetsForBothRulesAtLeast=C597.rules.relaxedEnding.wrongOffsetsWithZeroMatchingQueriesBounds[0];
console.log(JSON.stringify({C594,C595,C596,C597,oldTextReadAgain:false,independentlyVerifiedManuscriptReadings:0}));

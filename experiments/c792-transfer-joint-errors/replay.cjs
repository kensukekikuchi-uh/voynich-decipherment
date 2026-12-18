'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function verify(file,hash){
 const data=fs.readFileSync(file);
 if(crypto.createHash('sha256').update(data).digest('hex')!==hash)throw Error('predecessor SHA-256 mismatch');
 return String(data);
}
if(process.argv.length!==4)throw Error('use the existing aggregate and static replay');
const j=JSON.parse(verify(process.argv[2],'95c6ec593ff85a88860a4445440a396ef677e760870d58edb4b6dc731907f0f3'));
verify(process.argv[3],'b580fd8a04ae4c0ad0a968cac664781417fd7cc1824c385a852567001b075c1e');
const [a,b]=['H>V','V>H'].map(k=>j.c367.out[k]);
const wordError=a.differ[0],nWords=a.total[0],nChars=a.total[1],initialWrong=a.total[2];
const wordRight=nWords-wordError,badChars=a.differ[1],rightInBad=badChars-initialWrong,
 rightAll=nChars-initialWrong;
const [f,r]=[a,b].map(x=>[x.diag.changedOnlyCorrected,x.diag.changedOnlyBroken,x.diag.changedOnlyStillWrong]);
if(JSON.stringify(a.total)!==JSON.stringify(b.total)||JSON.stringify(a.differ)!==JSON.stringify(b.differ)||
  JSON.stringify(j.c367.held)!=='[56,51,12]'||nChars!==328||initialWrong!==17||
  [a,b].some(x=>x.diag.changed!==7||x.diag.alternatives!==7||x.diag.heldChangedSeen1!==10||
  x.diag.heldChangedSeen2!==0||x.diag.maxDistinctRowSupport!==1)||
  f[0]!==a.diag.heldChangedSeen1||r[2]!==0)throw Error('predecessor cohort gate');
// Static match to the archived opposite-direction modes on the *same* equal-length
// word pairs: roles match, and seven different alternatives occur once each.
const hitsBoth=r[0], fOnly=f[0]-r[0], neither=initialWrong-f[0];
const C792={wordPositions:nWords,initiallyDifferentCharacterPositions:initialWrong,
 commonTrainingExposure:10,exactJointCorrections:{both:hitsBoth,HToVOnly:fOnly,VToHOnly:0,neither},
 reverseTiesAmongExposedOriginallyWrong:fOnly,
 HToVDifferentWrongAndVToHCopied:f[2],neitherDirectionChangedAmongOriginDiscrepancies:neither-f[2],simultaneousOutputAgreementOnOriginallyDifferent:fOnly,
 sameManuscriptEditorialReferencesNotInk:true};
function wordOne([fixed,damage]){
 const remaining=initialWrong-fixed,actualErrors=remaining+damage;
 return {originallyWrongRemaining:remaining,letterErrorsAfterTransformation:actualErrors,
  originallyDisagreeingWordsWithEveryOldErrorRemovedBeforeCountingNewDamage:
    [Math.max(0,wordError-remaining),Math.min(wordError,fixed)],
  possibleFullyRepairedPreviouslyWrongWordUpper:fixed,
  originallyExactWordCharactersNewlyDamagedBounds:[Math.max(0,damage-rightInBad),damage],
  countOnlyFinalExactWordUpper:wordRight-Math.sign(Math.max(0,damage-rightInBad))+fixed,
  longestWordNecessaryToAtLeastMatchOldWholeWordCount:Math.ceil(actualErrors/wordError),
  longestWordNecessaryToExceedOldWholeWordCount:Math.ceil(actualErrors/(wordError-1))};
}
const C793={initiallyExactWords:[wordRight,nWords],initiallyAgreeingCharacterSlotsInsideWrongWords:rightInBad,
 HToV:wordOne(f),VToH:wordOne(r),
 reachingHToVCountUpperNeedsAtLeastThisManyDamagedCharsInOneInitiallyExactWord:f[1]-rightInBad,
 reachingVToHCountUpperNeedsAtLeastThisManyFullyRepairedSingletonWords:
 Math.max(0,r[0]-(rightInBad-r[1])),
 actualFinalExactWordCountsUnknown:true};
function maps(es){
 return [0,1].map(side=>{
  const g=new Map(),p=new Map();
  for(const e of es){const k=e[side],v=e[1-side];if(!g.has(k))g.set(k,new Set());g.get(k).add(v);}
  for(const [k,fan] of g)if(fan.size===1)p.set(k,[...fan][0]);
  return {g,p};
 });
}
function verifyTable(edges,parts,checkAllRolesCanBeInterior=true){
 if(new Set(edges).size!==7||edges.some(e=>e.length!==2||e[0]===e[1]))throw Error('synthetic training alternatives');
 const [H,V]=maps(edges), counts={n:0,D:0,C:[0,0],B:[0,0],W:[0,0],contested:new Set(),
 bothBroken:0,bothBrokenEqual:0,outputsEqual:0};
 for(const [x,y,n] of parts){
  const a=H.p.get(x)??x,b=V.p.get(y)??y;
  counts.n+=n;
  if(x!==y){
   counts.D+=n; counts.C[0]+=n*(a===y);counts.C[1]+=n*(b===x);
   counts.W[0]+=n*(a!==x&&a!==y);counts.W[1]+=n*(b!==y&&b!==x);
   if(V.g.get(y)?.has(x)&&b!==x)counts.contested.add(y);
  }else{
   counts.B[0]+=n*(a!==x);counts.B[1]+=n*(b!==y);
   if(a!==x&&b!==y){counts.bothBroken+=n;counts.bothBrokenEqual+=n*(a===b);}
  }
  counts.outputsEqual+=n*(a===b);
 }
 if(counts.n!==nChars||counts.D!==initialWrong||JSON.stringify(counts.C)!==JSON.stringify([f[0],r[0]])||
    JSON.stringify(counts.B)!==JSON.stringify([f[1],r[1]])||JSON.stringify(counts.W)!==JSON.stringify([f[2],r[2]]))
   throw Error('synthetic table must match observed marginal counts');
 // The padded example can give every word two neutral end slots. Later, put
 // the 17 differing interiors in the 12 non-identical words. The remaining
 // active equal slots can be allocated to either cohort, with no positions fixed.
 if(checkAllRolesCanBeInterior){
  const activeEqual=counts.B[0]+counts.B[1]-counts.bothBroken;
  if(initialWrong<wordError||initialWrong>badChars-2*wordError||
    activeEqual>nChars-2*nWords-initialWrong)throw Error('interior word packing');
 }
 return counts;
}
const bLimit=Math.min(f[1],r[1]);
const training=['ab','cd','ed','pq','qp','rs','st'],
 unequal=[['a','b',6],['c','d',4],['a','e',2],['x','y',5]];
let hist=new Set(),examples=0;
for(let x=0;x<=bLimit;x++)for(let e=0;e<=x;e++){
 const q=verifyTable(training,[...unequal,
  ['a','a',f[1]-x],['b','b',r[1]-x],['p','p',e],['s','s',x-e],['z','z',rightAll-f[1]-r[1]+x]]);
 if(q.bothBroken!==x||q.bothBrokenEqual!==e||q.outputsEqual!==rightAll-f[1]-r[1]+x+e+fOnly)
  throw Error('synthetic endpoints');
 hist.add(q.outputsEqual);examples++;
}
// Two or more incoming alternatives for each contested reverse key, and
// at least one degree-one reverse key for the observed reciprocal success.
const maxContested=Math.min(fOnly,Math.floor((a.diag.alternatives-1)/2));
const three=[['a','b',6],['c','d',2],['f','g',1],['i','j',1],['a','e',2],['x','y',5]];
const cases=[
 verifyTable(['ab','cd','ed','fg','hg','ij','kj'],[...three,['a','a',138],['b','b',59],['z','z',114]]),
 verifyTable(['ab','cd','bd','fg','hg','ij','kj'],[...three,['a','a',79],['b','b',59],['z','z',173]]),
 verifyTable(['ab','ba','ca','fg','hg','ij','kj'],[
  ['a','b',6],['c','a',2],['f','g',1],['i','j',1],['a','e',2],['x','y',5],['c','c',79],['b','b',59],['z','z',173]])
];
if(cases.some(x=>x.contested.size!==maxContested)||cases[0].bothBroken!==0||
 cases[1].bothBroken!==bLimit||cases[1].bothBrokenEqual!==0||cases[2].bothBrokenEqual!==bLimit)throw Error('three-contested-key fixtures');
const C794={initiallyIdenticalCharacters:rightAll,newDamageInBothDirections:[0,bLimit],
 HToVOnlyNewDamageAtLeast:f[1]-bLimit,bothNewlyDamagedButOutputsEqual:[0,bLimit],
 standaloneOutputEqualityInAnonymousFixtures:[Math.min(...hist),Math.max(...hist),hist.size],
 syntheticCountTableCombinations:examples,maxDistinctObservedReverseTiedSourceRoleKeys:maxContested,
 ifAllThreeTiedKeysPresentOnlyPossibleSharedNewDamageCounts:[0,bLimit],
 ifAllThreeTiedKeysPresentTheOnlyActiveReverseKeyIsInternal:r[0]+r[1]>nWords,
 ifAllThreeTiedKeysPresentOnlyPossibleSharedWrongButEqualOutputCounts:[0,bLimit],
 actualDamageOverlapUnknown:true};
const C795={HToVThenVToHGuaranteedRoundTripFailureAmongOriginallyWrongAtLeast:fOnly,
 VToHThenHToVGuaranteedRoundTripFailureAmongOriginallyEqualAtLeast:f[1]-bLimit,
 characterSlotsOfThoseInsideOriginallyIdenticalWordsAtLeast:Math.max(0,f[1]-bLimit-rightInBad),
 successfulRoundTripDoesNotImplyFirstOutputMatchesReference:true,
 originalSourcesRead:false,tokenPositionsDisclosed:false,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C792},{C793},{C794},{C795}])console.log(JSON.stringify(x));

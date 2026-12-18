'use strict';
const exactBound=[{"edition":"ZL","lowerQuireParity":"odd","bound":[31,524]},{"edition":"ZL","lowerQuireParity":"even","bound":[15,312]},{"edition":"IT","lowerQuireParity":"odd","bound":[211,2568]},{"edition":"IT","lowerQuireParity":"even","bound":[113,2487]},{"edition":"RF","lowerQuireParity":"odd","bound":[126,2415]},{"edition":"RF","lowerQuireParity":"even","bound":[163,3607]}];
const dist=(a,b)=>a.length===b.length?[...a].reduce((s,x,i)=>s+Number(x!==b[i]),0):Infinity;
const range=(s,n)=>n===0?['']:range(s,n-1).flatMap(a=>[...s].map(b=>a+b));
let syntheticPairs=0;
for(const alphabet of ['ab','abc','abcd'])for(let n=1;n<=4;n++){
 const vals=range(alphabet,n);
 for(let i=0;i<vals.length;i++)for(let j=0;j<i;j++){
  const a=vals[i],b=vals[j],d=dist(a,b);
  const common=vals.filter(x=>dist(a,x)<=1&&dist(b,x)<=1);
  if(common.length!==(d===1?alphabet.length:d===2?2:0))throw Error('one-substitution ball');
  if(common.filter(x=>x!==a&&x!==b).length!==(d===1?alphabet.length-2:d===2?2:0))throw Error('strict near');
  syntheticPairs++;
 }
}
const root='aza', endings='bcdefg';
const hits=[...endings].map(c=>'az'+c), misses=[...endings].map(c=>'ay'+c);
const opts=(v)=>({exact:v.filter(x=>dist(root,x)===0).length,near:v.filter(x=>dist(root,x)===1).length});
const overlap=(T)=>({slotCount:T.length,sideNear:['aa','bb'].map(x=>T.filter(y=>dist(x,y)===1).length),slotsWithAnyNear:T.filter(y=>['aa','bb'].some(x=>dist(x,y)===1)).length});
const triple=['aa','bb','cc'];
const output={
 C1051:{oldExactCopyUpperBoundsOnly:exactBound,actualSameEligibleSlotNearEditSummaryAvailable:false,sameLengthOnlyNewRule:true,syntheticMatchAndMissCounters:[opts(hits),opts(misses)]},
 C1052:{radiusOneIntersectionForDistinctCandidateDistanceOne:'q',forTwo:2,forAtLeastThree:0,strictCommonOneSubstitutionForDistanceOne:'q-2',artificialPairChecks:syntheticPairs,otherSideNearIfThisSideExact:'iff inter-candidate Hamming distance 1'},
 C1053:{syntheticSamePairMarginsDifferentSlotUnion:[overlap(['ab','cc']),overlap(['ac','bc'])],syntheticThreeCandidates:{distanceEachPair:dist(triple[0],triple[1]),jointRadiusOneCenters:range('abc',2).filter(x=>triple.every(y=>dist(x,y)<=1)).length}},
 C1054:{frozenUnit:'one eligible lower editorial slot in one edition and parity',neededBuckets:['min Hamming 0','min Hamming 1','min Hamming >=2 or Infinity'],unequalLengthCandidateDistance:'Infinity',noRawDataRead:true,physicalOrSemanticReadingConfirmed:0}
};
process.stdout.write(JSON.stringify(output)+'\n');

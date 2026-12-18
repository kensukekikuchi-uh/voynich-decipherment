'use strict';
const x={"poolSizes":{"2":1,"4":3},"assignmentHist":{"8,0":1,"8,1":2,"12,6":1,"12,4":2},"fullLabelLetters":20,"tripletAbsentSlots":4,"permutations":420,"labelOrderCap":8,"controls":[[240,1200,0,0],[240,960,24,24],[240,720,40,64]],"rowCount":46,"triplesWithExactSolution":0};
function* parts(n,m=1){if(!n){yield [];return}for(let i=m;i<=n;i++)for(const p of parts(n-i,i))yield [i,...p]}
const fact=[1];for(let i=1;i<=8;i++)fact.push(i*fact.at(-1));
function perms(p){return fact[p.reduce((a,b)=>a+b,0)]/p.reduce((a,b)=>a*fact[b],1)}
const attempts=[],found=[];
for(let g=3;g<=8;g++){
 const h=x.fullLabelLetters-3*g;if(h<3||h>x.labelOrderCap)continue;
 const aa=[...parts(g)],bb=[...parts(h)];
 const fit=[];
 for(const a of aa)for(const b of bb)if(3*perms(a)+perms(b)===x.permutations)fit.push([a,b]);
 attempts.push({commonLength:g,specialLength:h,possibleCommonAnagramCounts:[...new Set(aa.map(perms))].sort((a,b)=>a-b),
  fits:fit.length});
 found.push(...fit);
}
const parsed=Object.entries(x.assignmentHist).map(([k,n])=>[...k.split(',').map(Number),n]);
const size4pairs=parsed.filter(z=>z[0]===12);
const size2pairs=parsed.filter(z=>z[0]===8);
if(found.length!==1||!found[0].every(p=>p.reduce((a,b)=>a+b,0)===5))throw Error('not equal anonymous length');
const afterDedup=x.controls.map(z=>z.map(n=>n/4));
if(afterDedup.some(z=>z.some(n=>!Number.isInteger(n))))throw Error('anon control cycle');
const trigMiss=afterDedup[2][2];
const output={
 C1169:{poolSizeHistogram:x.poolSizes,threeSizeFourPoolsMustCoincide:true,sizeTwoPoolDisjoint:true,underlyingSingleLabelCohortSameByFixedNormalizationAudit:true,namesNotRead:true},
 C1170:{candidateLengthCases:attempts,anagramOrdersTotal:x.permutations,conditionalMultiplicityPartitions:found[0],allFourLabelsLengthFive:true,rawSpellingsOrLabelSlotsRecovered:false},
 C1171:{pairFitCountsAmongSameShape:size4pairs.flatMap(([,n,k])=>Array(k).fill(n)).sort((a,b)=>a-b),pairFitCountsOneSpecialSlot:size2pairs.flatMap(([,n,k])=>Array(k).fill(n)).sort((a,b)=>a-b),allThreeSameShapePairsPassButNoSharedTriple:x.triplesWithExactSolution===0},
 C1172:{orderedPairFitsAmongThreeSameShape:[4,4,6],twoSizeFourFitPairsHaveSameSourceIntersectionCardinality:true,sizeSixFitPairHasDifferentIntersectionCardinality:true,unorderedReferenceOverlapCardinalitiesDistinct:3,actualCardinalitiesKnown:false},
 C1173:{oldQueryControlComparisons:x.controls[0][0],distinctNumberedBodyRowByWordTypeControls:afterDedup[0][0],missingSomeBigram:afterDedup[1][2],missingSomeTrigram:trigMiss,missingTrigramPositions:afterDedup[2][3],sameCountsAsOldPercentagesButNotSameUnits:true},
 C1174:{trigramMissControlsMustBeUniqueToOneAdmittedRow:trigMiss,lowerDistinctSpellingCountAcrossLengthFiveControls:trigMiss+Math.ceil((afterDedup[0][0]-trigMiss)/x.rowCount),doesNotEstablishRarityOnManuscriptOrOtherVersions:true},
 C1175:{actualShapeIdentitiesAndWordsUnknown:true,actualTranslationOrManuscriptReadings:0,oldReplaysExecuted:false,originalDataRead:false}
};
process.stdout.write(JSON.stringify(output)+'\n');

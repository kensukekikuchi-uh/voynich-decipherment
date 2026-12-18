'use strict';
const x={"exactFound":43,"exactMissing":34,"found":{"own":[[43,293,0,0],[43,250,0,0],[43,207,0,0]],"other":[[43,293,0,0],[43,250,0,0],[43,207,10,17]]},"missing":{"own":[[34,272,2,3],[34,238,9,17],[34,204,22,58]],"other":[[34,272,0,0],[34,238,0,0],[34,204,12,17]]}};
const [chF,nF,hF,pF]=x.found.other[2], [chM,nM,hO,pO]=x.missing.own[2];
const [chM2,nM2,hX,pX]=x.missing.other[2];
if(chF!==x.exactFound||chM!==x.exactMissing||chM2!==chM||nM2!==nM||x.found.own[2][3]!==0||x.found.other[1][3]!==0||x.missing.other[1][3]!==0)throw Error('cohort gates');
const bound=(n,a,b)=>[Math.max(0,a+b-n),Math.min(a,b)];
const misses=bound(nM,pO,pX), affectedBoth=bound(chM,hO,hX);
const flip=(a,b)=>[a-b[1],a-b[0]];
const out={
 C1194:{nIndexedChaptersOwnExact:chF,queriedTrigramPositions:nF,missesInOwn:0,missesInOther:pF,nIndexedChaptersAnyOtherMiss:hF,allRelevantBigramsCoveredInOther:true},
 C1195:{chapterExclusiveTrigramTypeCountBounds:[hF,pF],exclusiveTypesCannotBeOtherPoolMissInDifferentChapter:true,actualTypesUnknown:true},
 C1196:{ownLiteralAbsentNames:chM,queriedTrigramPositions:nM,ownMisses:pO,otherMisses:pX,ownMissesRecoveredByOtherBounds:flip(pO,misses),newMissesMovingToOtherBounds:flip(pX,misses),missesEvenAfterPoolingBothBounds:misses},
 C1197:{ownTrigramIncompletelyCoveredHeadings:hO,otherTrigramIncompletelyCoveredHeadings:hX,ownIncompleteOtherCompleteBounds:flip(hO,affectedBoth),ownCompleteOtherIncompleteBounds:flip(hX,affectedBoth),bothPoolsUnionIncompleteBounds:[0,affectedBoth[1]],bothPoolsUnionCompleteBounds:[chM-affectedBoth[1],chM]},
 C1198:{exactOwnPositiveStratumWithTrigramExclusiveRule:{correct:hF,abstain:chF-hF,wrong:0},exactOwnPositiveStratumBigramRuleAllAbstain:true,casesWrongImpossibleUnderTrigramRule:chF+chM-hO,otherCasesOutcomesNotFixed:hO,fullyCoveredHeadingsUsingOtherPoolOnly:chF+chM-hF-hX,fullyCoveredHeadingsUsingBothPoolsLowerBound:chF+chM-affectedBoth[1],comparisonPoolExposuresMatched:false,independentManuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

'use strict';
const x={exact:[32,11,2,32,18],exactOdd:[17,5,2,15,8],exactEven:[15,6,0,17,10],trueExactOtherTriAffected:10,noTrueExactOtherTriAffected:12};
const [trueOnly,trueAndOther,otherOnly,noHits]=x.exact;
const oddWrongEdges=x.exactOdd[4], oddTrueAndOther=x.exactOdd[1];
const wrongOnlyOdd=x.exactOdd[2], wrongOnlyEdgeCap=oddWrongEdges-oddTrueAndOther;
if(x.exactEven[2]!==0||wrongOnlyOdd!==otherOnly||wrongOnlyEdgeCap<otherOnly||wrongOnlyEdgeCap>=2*otherOnly)throw Error('wrong-only multiplicity');
const correctTExact=x.trueExactOtherTriAffected, maxNewTrueAmongEEmpty=Math.min(noHits,x.noTrueExactOtherTriAffected);
const out={
 C1251:{sameNormalizedKnownLatinCorpusAndChapterIndexing:true,EStates:{trueOnly,trueAndOther,otherOnly,noHits},trueExactTotal:trueOnly+trueAndOther},
 C1252:{twoOrMoreExactCandidateIndicesForceTAbstention:true,TWithOneExactCandidateCanOnlyNameItOrAbstain:true},
 C1253:{TCorrectInTrueExactCases:correctTExact,EOnlyTrueButTAbstains:trueOnly-correctTExact,ETwoOrMoreButTrueExactAndTAbstains:trueAndOther},
 C1254:{newTCorrectPossibleOnlyInEEmpty:true,numberPossibleNewTCorrectUpperBound:maxNewTrueAmongEEmpty,totalTCorrectBounds:[correctTExact,correctTExact+maxNewTrueAmongEEmpty],EUniqueCorrectCount:trueOnly,upperBoundAllowsNoNewCorrectT:true},
 C1255:{otherOnlyQueriesAllOdd:true,oddWrongOnlyRows:wrongOnlyOdd,wrongOnlyEdgeCap,uniqueEWrongResponseCountBounds:[Math.max(0,2*otherOnly-wrongOnlyEdgeCap),otherOnly]},
 C1256:{fallbackTScope:'E-empty queries only',anyEMultipleCandidateQueryCannotBeDisambiguatedByT:true,inheritedUniqueEWrongCountBounds:[1,2],actualFallbackScoresUnknown:true},
 C1257:{historicalUnmaskedIndexOnly:true,sourceDataReopened:false,oldReplayExecuted:false,manuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

'use strict';
const T=[[[[32,11,2,32,18],[42,25,3,7,50]],24,5],[[[17,5,2,15,8],[24,10,2,3,23]],12,2],[[[15,6,0,17,10],[18,15,1,4,27]],12,3]];
const [all,odd,even]=T;
const [E,S]=all[0], ownExact=E[0]+E[1], gainedTrue=all[1], lost=all[2];
const fixedCorrect=S[0]-E[0]+lost;
function split(x) {
 const [E,S]=x[0], alreadyOwn=E[0]+E[1],g=x[2], noExactCorrect=S[0]-E[0]+g;
 return {fromUnmaskedEEmptyFixedCorrect:noExactCorrect,persistentWrongCompetitorCases:g,overallCorrectMaskedUpperBound:noExactCorrect+alreadyOwn-g+E[2]};
}
// Artificial whole-word example using the archived predicate shape, not source text.
const name='abcdef', fake=[[name],['abcdxy']];
function common(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i;}
function ends(a,b){if(a===b)return true;const p=common(a,b);return p>=4&&a.length-p<=2&&b.length-p<=2;}
const hits=(rows,relaxed)=>rows.map((x,j)=>x.some(w=>relaxed?ends(name,w):w===name)?j:-1).filter(j=>j>=0);
const beforeE=hits(fake,false),beforeS=hits(fake,true),afterS=hits(fake.map(r=>r.filter(w=>w!==name)),true);
const synthetic=[beforeE,beforeS,afterS];
if(JSON.stringify(synthetic)!=='[[0],[0,1],[1]]'||fixedCorrect!==15||ownExact!==43||gainedTrue!==24||lost!==5)throw Error('scope check');
const out={
 C1265:{queryExactTokensMaskedGlobally:true,maskedEAlwaysEmpty:true,fixedSNoNewCandidatesAfterMask:true,referenceIndexStillIncludesTrueChapter:true},
 C1266:{exactEmptyQueriesUnchanged:E[3],unchangedCorrectSSingletons:fixedCorrect,retainedTrueCandidatesOverallBounds:[gainedTrue,S[0]+S[1]]},
 C1267:{formerExactFirstCorrectWithPersistentWrongSCompetitors:lost,canStillBeCorrectSSingletonAmongThese:0,syntheticAnswerCandidatesE_S_maskedS:synthetic},
 C1268:{originalExactFirstCorrect:E[0]+fixedCorrect,retainedCorrectSingletonBoundsAmongThem:[fixedCorrect,S[0]],retainedCorrectCandidateBoundsAmongThem:[fixedCorrect,E[0]+fixedCorrect],maximumTheseCouldFlipToWrong:lost},
 C1269:{safeCorrectMaskedSSingletonBoundsAcrossAllQueries:[fixedCorrect,fixedCorrect+ownExact-lost+E[2]],boundEndpointsNotAssertedHistoricallyAttained:true},
 C1270:{odd:split(odd),even:split(even),actualHistoricalMaskedScoresUnknown:true},
 C1271:{wrongCandidatePairsGuaranteedRetained:S[4]-E[4],wrongCandidatePairsGuaranteedRetainedOddEven:[odd[0][1][4]-odd[0][0][4],even[0][1][4]-even[0][0][4]],queriesGuaranteedStillWrongCapable:(S[1]+S[2])-(E[1]+E[2]),wrongOnlyAfterMaskUpperBound:S[1]+S[2]-(gainedTrue-fixedCorrect),artificialTokensOnly:true,confusesFixedCandidateSupportWithNewExclusivity:false,oldReplayExecuted:false,originalDataRead:false,manuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

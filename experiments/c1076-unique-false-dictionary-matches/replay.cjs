'use strict';
const x={"cleanD1":{"all":[45,45,45,0,0,0,0],"present":[45,45,45,0,0,0,0]},"cleanD2":{"all":[45,10,8,2,4,31,10],"present":[10,10,8,2,0,0,3]},"erasedD1":{"all":[45,45,44,1,0,0,1],"present":[45,45,44,1,0,0,1]},"erasedD2":{"all":[45,10,8,2,4,31,12],"present":[10,10,8,2,0,0,3]},"changedD1":{"all":[45,45,44,1,0,0,1],"present":[45,45,44,1,0,0,1]},"changedD2":{"all":[45,10,7,3,4,31,13],"present":[10,10,7,3,0,0,4]}};
function vals(q){const a=q.all,p=q.present;return {on:p[6],off:a[6]-p[6],correctSingleton:p[2],correctWithRivals:p[3],wrongOnly:a[4],noResults:a[5],total:a[0],eligible:p[0]}}
const C=vals(x.cleanD2),E=vals(x.erasedD2),F=vals(x.changedD2);
const c1=vals(x.cleanD1),e1=vals(x.erasedD1),f1=vals(x.changedD1);
function* comps(sum,n,lo){
 if(n===0){if(sum===0)yield [];return;}
 for(let i=lo;i<=sum-(n-1)*lo;i++)for(const a of comps(sum-i,n-1,lo))yield [i,...a];
}
const pairs=new Set(),clean=new Set(),joint=new Set();
for(const z of comps(C.off,C.wrongOnly,1)){
 clean.add(z.slice().sort((a,b)=>a-b).join(':'));
 for(const inc of comps(E.off-C.off,z.length,0)){
  const before=z.filter(x=>x===1).length;
  const after=z.filter((x,i)=>x+inc[i]===1).length;
  pairs.add(before+':'+after);
  joint.add(after);
 }
}
const pairList=[...pairs].map(x=>x.split(':').map(Number)).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
const bounds=(x)=>[Math.min(...x),Math.max(...x)];
const minmax=bounds(pairList.map(x=>x[0])), jbounds=bounds([...joint]);
const outputs={
 C1076:{newRawSourceRead:false,controlHasKnownAnswerAndPlantedCipher:true,frozenNumberOfQueries:C.total,caseSizesD2:[C.eligible,C.total-C.eligible],marginsD2:{clean:C,erasure:E,error:F},marginsD1:{clean:c1,erasure:e1,error:f1}},
 C1077:{cleanFalseCandidateSizesAcrossWrongOnlyCaseMultisets:[...clean].sort(),forcedWrongSingletonRange:minmax,cleanCorrectSingletons:C.correctSingleton,cleanCorrectAmongSingletons:[[C.correctSingleton,C.correctSingleton+minmax[1]],[C.correctSingleton,C.correctSingleton+minmax[0]]]},
 C1078:{nestingAlreadyEstablishedInC477:true,staticModelOrder:['clean E','erasure','unmarked replacement'],candidateSetsNestedAtEachFixedQuery:true,unchangedD2DictionaryAndEncodedHeldQuery:true},
 C1079:{D2OffDictionarySameWrongOnlyTrials:C.wrongOnly,D2OffDictionarySameNoResults:C.noResults,D2OffDictionaryWrongCandidateEdges:[C.off,E.off,F.off],sameCandidateSetsOnAllOffDictionaryQueriesAcrossNoisyModes:E.off===F.off,newEdgesLimitedToAlreadyNonempty:true},
 C1080:{D2CorrectInDictionaryNewEdgesCleanToErasureAndErasureToError:[E.on-C.on,F.on-E.on],D2WithCorrectInDictionaryAllQuerySetsCleanErasureSame:E.on===C.on,errorAddsOneRivalToOneFormerlyUniqueTrueAnswer:true,D1BothNoiseModesSameCandidateSets:e1.on===f1.on,cleanD2WrongEdgesToNonD1Words:C.on+C.off-c1.on,unmarkedOnlyNewD2RivalOutsideD1:true,minUnmarkedD2WrongEdgesOutsideD1:F.on+F.off-f1.on},
 C1081:{stableSingletonTrueAcrossAllThreeRuns:F.correctSingleton,stableSingletonFalseRange:jbounds,stableSingletonConditionalPrecision:[[F.correctSingleton,F.correctSingleton+jbounds[1]],[F.correctSingleton,F.correctSingleton+jbounds[0]]],cleanNoisyFalseSingletonPossiblePairs:pairList,agreementAcrossNestedNoiseModesIsNotIndependent:true},
 C1082:{actualWrongQueryOrWordIdentitiesKnown:false,controlNotNaturalErrorSample:true,manuscriptDecodingTested:false,independentlyVerifiedManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(outputs)+'\n');

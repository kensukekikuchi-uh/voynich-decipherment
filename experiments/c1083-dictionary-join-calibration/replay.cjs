'use strict';
const marg={"D1Clean":[45,45,45,0,0,0,0],"D1Erase":[45,45,44,1,0,0,1],"D1Error":[45,45,44,1,0,0,1],"D2Clean":[45,10,8,2,4,31,10],"D2Erase":[45,10,8,2,4,31,12],"D2Error":[45,10,7,3,4,31,13]};
const trueIDs=Array.from({length:45},(_,i)=>'correct'+i);
const trueD2=new Set(Array.from({length:10},(_,i)=>i));
const clean=Array.from({length:45},(_,i)=>new Set(trueD2.has(i)?[trueIDs[i]]:[]));
for(const [i,k] of [[0,1],[1,2],[10,1],[11,2],[12,2],[13,2]])for(let j=0;j<k;j++)clean[i].add('other'+i+'_'+j);
const clone=x=>x.map(a=>new Set(a));
const eras=clone(clean);eras[10].add('fresh1');eras[11].add('fresh2');
const error=clone(eras);error[2].add('onlyUnknown');
const one=(L,truth)=>L.map((q,i)=>[q.size,q.has(truth[i])]);
function stats(L){const v=one(L,trueIDs),r=[0,0,0,0];for(const [n,t]of v)r[t?n===1?0:1:n?2:3]++;return r}
const union=(L,R)=>L.map((x,i)=>new Set([...x,...R[i]]));
const inter=(L,R)=>L.map((x,i)=>new Set([...x].filter(y=>R[i].has(y))));
const D1=trueIDs.map(x=>new Set([x]));
const synth=new Set();
for(const [i,w] of [[10,'fresh1'],[10,'differentHeading'],[2,'differentHeading'],[40,'differentHeading']]){
 const Z=clone(D1);Z[i].add(w);
 const i1=stats(inter(Z,eras)),i2=stats(inter(Z,error));
 if(JSON.stringify(i1)!==JSON.stringify(i2)||i1[0]!==10||i1[1]!==0||i1[2]>1)throw Error('intersection');
 synth.add([i1[2],stats(union(Z,eras))[1],stats(union(Z,error))[1]].join(','));
}
const cleanIntersection=stats(inter(D1,clean)),cleanUnion=stats(union(D1,clean));
if(JSON.stringify(cleanIntersection)!=='[10,0,0,35]'||JSON.stringify(cleanUnion)!=='[39,6,0,0]')throw Error('clean combinations');
const out={
 C1083:{sameKnownQueries:marg.D1Clean[0],fixedAggregateMargins:marg,candidateSetsFromDifferentDictionariesShareOneExactPredicate:true,dictionaryTruthSupportD1Guaranteed:true},
 C1084:{cleanUnionAlreadyEqualsC478PerQueryOracleAddition:true,cleanIntersection:{singleCorrect:10,correctWithRivals:0,wrongOnly:0,noResult:35},cleanUnion:{singleCorrect:39,correctWithRivals:6,wrongOnly:0,noResult:0}},
 C1085:{noisyIntersectionsExactlyEqualAtAllQueries:true,noisyIntersectionSinglyCorrect:10,noisyIntersectionCorrectWithRivals:0,noisyIntersectionPossibleSinglyWrong:[0,1],anyFalseCrossDictionarySingletonMustBeD2UnavailableTruth:true},
 C1086:{possibleNoisyUnionQueriesWithCorrectAndRivals:[6,7,8],possiblePairsErasureThenUnknown:[[6,7],[7,7],[7,8]],pairedUnionEachAlwaysIncludesEveryTrueAnswerBecauseD1Does:true,wrongEdgesByPossibleSharedWrongEdge:[[13,14],[12,13]]},
 C1087:{abstractConstructionTripleFields:['noisy intersection singleton wrong','erasure union with rivals','error union with rivals'],artificialPossibleTuples:[...synth].sort().map(k=>k.split(',').map(Number)),actualLexiconIntersectionForTheFalseCandidateKnown:false},
 C1088:{twoVocabulariesAreNotIndependentValidation:true,noNewDataAcquired:true,noisyRepairsNotIndependent:true,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

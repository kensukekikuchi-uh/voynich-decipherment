'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function verify(f,h){
 const b=fs.readFileSync(f);
 if(crypto.createHash('sha256').update(b).digest('hex')!==h)throw Error('fixed prior artifact hash');
 return String(b);
}
if(process.argv.length!==4)throw Error('requires the old anonymous control and static replay only');
const atlas=JSON.parse(verify(process.argv[2],'48bdac1249decdc7269d24d015bab60f10f5b5141157d39fa62bf60945cfdbc0'));
verify(process.argv[3],'938fc7d9c481be68ec666ab44b5a5c7053c044633b9a604afc4a07406b9e9766');
const known=atlas['2'],q=known.noisy,w=known.windows,T=q*w;
const {N,S}=known;
if(q!==77||w!==13824||N.locations[0]+N.locations[1]||N.locations[2]+N.locations[3]!==q||
 S.locations[0]+S.locations[1]!==q||N.chapters[0]||S.locations[0]!==S.chapters[0]||
 S.chapters[0]+S.chapters[1]!==q)throw Error('old cohort gate');
const nEmpty=N.locations[3],nNonEmpty=N.locations[2],sOnly=S.locations[0],sWrong=S.locations[4],nWrong=N.locations[4],
 Cmax=q-1,stageFn=q-nEmpty,chapAdded=Math.max(0,S.chapters[4]-(nEmpty-sOnly)*Cmax-N.chapters[4]),
 stageFpMin=nWrong+nEmpty-sOnly,stageFpMax=sWrong-chapAdded;
if(stageFpMin>stageFpMax||stageFpMax+stageFn>=sWrong)throw Error('stage bound');
const C837={samePlantedTwoWordQueries:q,samePositionChoicesPerQuery:w,
 sameQueryPositionPairs:T,stagePolicy:'use N when it returns any location, otherwise S',
 stageTruthCandidateInclusion:[nEmpty,q],allSIncludesGoldLocation:[q,q],
 uniqueGoldQueryCountStageAndAllS:[sOnly,sOnly],
 minimumAddedWrongChapterIncidencesDroppedByStage:chapAdded,
 anonymousWrongPositionPairBoundsStage:[stageFpMin,stageFpMax],
 anonymousAllPairErrorCountBoundsStage:[stageFpMin+stageFn,stageFpMax+stageFn],
 exactAllPairErrorCountAllS:sWrong,
 pairAccuracyGainFromStageAtLeastFraction:[sWrong-(stageFpMax+stageFn),T],
 exactTrueCandidateInclusionLossFraction:[stageFn,q],
 actualPerQueryFalseSetsNotReconstructed:true};
const NWrongChapterInc=N.chapters[4],kMax=Math.floor((nNonEmpty*Cmax-NWrongChapterInc)/(Cmax-1));
function abstractCountFixture(k,extendEmpty){
 const A=Array.from({length:53},(_,i)=>({Nw:i<k?1:2,Nc:1,NtrueChapter:false}));
 const B=Array.from({length:9},(_,i)=>{
  const c=i===8?74:71;return {Nw:c+1,Nc:c,NtrueChapter:true};
 });
 B[0].Nw+=93+k;
 const E=Array.from({length:15},()=>({Nw:0,Nc:0,NtrueChapter:false}));
 const refs=[...A,...B,...E];
 function sum(f){return refs.reduce((a,r)=>a+f(r),0);}
 if(sum(x=>x.Nw)!==850||sum(x=>x.Nc)!==695||refs.filter(x=>x.Nw===1).length!==k)throw Error('hypothetical N reconstruction');
 for(const [i,x] of refs.entries()){
   x.Sw=x.Nw;x.Sc=x.Nc;
   if(i>=68){x.Sc=extendEmpty?76:1;x.Sw=x.Sc;}
 }
 let add=2100-sum(x=>x.Sc);
 for(let i=0;i<62&&add>0;i++){
   const z=Math.min(76-refs[i].Sc,add);refs[i].Sc+=z;refs[i].Sw+=z;add-=z;
 }
 if(add)throw Error('synthetic extra chapter allocation');
 refs[extendEmpty?68:53].Sw+=3835-sum(x=>x.Sw);
 if(sum(x=>x.Sw)!==3835||sum(x=>x.Sc)!==2100||refs.filter(x=>!x.Sw).length!==6||
  refs.some(x=>x.Sw<x.Nw||x.Sc<x.Nc||x.Sw<x.Sc||x.Sw>=w||x.Sc>76))
    throw Error('hypothetical S reconstruction');
 return sum(x=>x.Nw||x.Sw);
}
let artificialSlots=0;
for(let k=0;k<=kMax;k++)for(const extendEmpty of [false,true]){
 if(abstractCountFixture(k,extendEmpty)!==(extendEmpty?stageFpMax:stageFpMin))
  throw Error('hypothetical margin endpoint');
 artificialSlots++;
}
const C838={alternativePolicy:'emit only a singleton N, else try S and emit only a singleton S',
 correctSingletonAnswersUnderAlternativeOrOnlyS:[sOnly,sOnly],
 alternateFalseSingletonAnswersFromNAnonymousBounds:[0,kMax],
 alternatePrecisionAmongEmittedAnswersAnonymousBoundsAsFractions:[[sOnly,sOnly+kMax],[sOnly,sOnly]],
 alwaysEvaluateSAndAbstainUnlessSingleton:{emittedAnswers:sOnly,truthAmongEmitted:sOnly,correctSingletonCoverage:[sOnly,q]},
 sameKnownLatinPlantedBoundarySetupNotManuscriptTruth:true,anonymousMarginFixturesCheckedForBothStageErrorEndpointsAndAllFalseSingletonCounts:artificialSlots,
 unknownActualNFalseSingletonCount:true,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C837},{C838}])console.log(JSON.stringify(x));

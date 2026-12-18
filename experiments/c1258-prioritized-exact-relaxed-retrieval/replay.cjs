'use strict';
const x=[[[[32,11,2,32,18],[42,25,3,7,50]],24,5],[[[17,5,2,15,8],[24,10,2,3,23]],12,2],[[[15,6,0,17,10],[18,15,1,4,27]],12,3]];
const [all,odd,even]=x,[E,S]=all[0];
const eTrue=E[0], sTrue=S[0], gainedTrue=all[1], lostUnique=all[2];
const newUnique=sTrue-eTrue+lostUnique;
const knownCorrect=eTrue+newUnique;
const combinations=new Set();
const configurations=[];
const oddEarlierOther=odd[0][0][1], oddEarlierWrongOnly=odd[0][0][2];
const oddEarlierWrongEdges=odd[0][0][4], oddLaterWrongEdges=odd[0][1][4], evenLaterWrongEdges=even[0][1][4];
if(oddEarlierWrongOnly!==2||even[0][0][2]!==0||newUnique!==15||knownCorrect!==47)throw Error('pinned margins');
for(const oldW of [[1,1],[1,2],[2,1]]){
 const oldSlack=oddEarlierWrongEdges-oddEarlierOther-oldW.reduce((a,b)=>a+b,0);
 if(oldSlack<0)continue;
 const originalSingletons=oldW.filter(n=>n===1).length;
 for(let gains=0;gains<4;gains++){
  const gainedAfter=oldW.map((_,i)=>+(gains>>i&1)),k=gainedAfter[0]+gainedAfter[1];
  const oldRemaining=oldW.filter((_,i)=>!gainedAfter[i]);
  for(let s=0;s<1<<oldRemaining.length;s++){
   const oldSizes=oldRemaining.map((n,i)=>(s>>i&1)?1:Math.max(2,n));
   if(oldRemaining.some((n,i)=>oldSizes[i]<n))continue;
   const oldStillWrongSingletons=oldSizes.filter(n=>n===1).length;
   for(let fresh=0;fresh<1<<(k+1);fresh++){
    const freshSizes=Array.from({length:k+1},(_,i)=>(fresh>>i&1)?1:2);
    const newWrongSingletons=freshSizes.filter(n=>n===1).length;
    const oldEEdgesOnSOwnAndOther=oddEarlierOther+oldSlack+oldW.reduce((a,n,i)=>a+(gainedAfter[i]?n-1:0),0);
    const oddMin=oldEEdgesOnSOwnAndOther+(odd[0][1][1]-oddEarlierOther)+oldSizes.reduce((a,b)=>a+b,0)+freshSizes.slice(1).reduce((a,b)=>a+b,0);
    const evenSlack=even[0][0][4]-even[0][0][1];
    const evenMin=even[0][1][1]+evenSlack+freshSizes[0];
    if(oddMin>oddLaterWrongEdges||evenMin>evenLaterWrongEdges)continue;
    const sWrong=oldStillWrongSingletons+newWrongSingletons, addedWrong=originalSingletons-oldStillWrongSingletons;
    combinations.add([sWrong,addedWrong].join(','));
    configurations.push([sWrong,addedWrong,sWrong+addedWrong]);
   }
  }
 }
}
const ranges=j=>[Math.min(...configurations.map(x=>x[j])),Math.max(...configurations.map(x=>x[j]))];
if(combinations.size!==11||ranges(0).join()!=='0,3'||ranges(1).join()!=='0,2'||ranges(2).join()!=='1,5')throw Error('anonymous multiplicity margins');
const out={
 C1258:{EIsSubsetOfS:true,exactFirstAnsweredSetContainsAllSOnlyAnswers:true,sharedDecisionsSameIndex:true},
 C1259:{EUniqueCorrect:eTrue,SUniqueCorrect:sTrue,newlyIncludedTrueInS:gainedTrue,lostEUniqueCorrectUnderS:lostUnique,newlyUniqueTrueFromEEmpty:newUnique,exactFirstCorrect:knownCorrect,correctOddEven:[odd[0][1][0]+odd[2],even[0][1][0]+even[2]],SOnlyCorrectOddEven:[odd[0][1][0],even[0][1][0]]},
 C1260:{SOnlyWrongBounds:ranges(0),exactFirstAdditionalWrongBounds:ranges(1),exactFirstTotalWrongBounds:ranges(2)},
 C1261:{feasiblePairsOfSOnlyWrongAndAddedWrongFromAnonymousDegreeMargins:[...combinations].sort().map(z=>z.split(',').map(Number)),realWrongOutputsIdentified:false},
 C1262:{precisionImprovesIfAddedWrongZeroOtherwiseDeclines:true,evenQuerySliceAdditionalWrong:0,evenQuerySlicePrecisionCannotDecline:true,SOnlyCorrectDividedByAnswers:'42/(42+w)',exactFirstCorrectDividedByAnswers:'47/(47+w+a)'},
 C1263:{SNoCandidateQueries:S[3],possibleMaximumExtraTrueOnlyIfThirdRuleTRestrictedToSEmpty:S[3],thirdRuleActuallyScored:false},
 C1264:{unseenEditionOrMaskedControl:false,manuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

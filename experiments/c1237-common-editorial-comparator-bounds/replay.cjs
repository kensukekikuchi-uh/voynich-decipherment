'use strict';
const x={broad:[[42,28],[35,15],[36,29]],small:[[57,1],[59,3],[57,0]]};
function margin(G,version){
 const lo=version.map(([N,P])=>Math.max(0,G-(N-P))),hi=version.map(([N,P])=>Math.min(G,P));
 const total=a=>a.reduce((n,k)=>n+k,0);
 const pairSums=[lo[0]+lo[1],lo[0]+lo[2],lo[1]+lo[2]];
 return {
  G,lo,hi,
  atLeastTwo:[Math.max(0,Math.max(...pairSums)-G,Math.ceil((total(lo)-G)/2)),Math.min(G,Math.floor(total(hi)/2),total(hi)-Math.max(...hi))],
  allThree:[Math.max(0,total(lo)-2*G),Math.min(...hi)]
 };
}
function pairMin(A,B){return (A[0]-A[1])+(B[0]-B[1])+1;}
const broad=Array.from({length:36},(_,G)=>margin(G,x.broad));
const small=Array.from({length:58},(_,G)=>margin(G,x.small));
if(broad.some(z=>z.atLeastTwo.join()!==[Math.max(0,z.G-20),z.G].join()||z.allThree.join()!==[0,Math.min(z.G,15)].join()))throw Error('broad specialization');
if(small.some(z=>z.atLeastTwo.join()!==[0,Math.min(z.G,1)].join()||z.allThree.join()!=='0,0'))throw Error('small specialization');
const sample=[0,20,21,35].map(G=>broad[G]);
const pairGuarantee=[[0,1],[0,2],[1,2]].map(([i,j])=>pairMin(x.broad[i],x.broad[j]));
if(pairGuarantee.join()!=='35,22,28')throw Error('pair threshold');
const out={
 C1237:{editionOrder:['ZL','IT','RF'],eligibleAndLiteralPositive:x,broadMinEditionDenominator:35,broadCommonGObserved:false},
 C1238:{lowerVersionPositiveInCommon:'max(0, G - edition eligible negatives)',upperVersionPositiveInCommon:'min(G, edition positives)',outsideCommonSetsUnspecified:true},
 C1239:{sharpSetBoundsOnly:true,broadExamples:sample},
 C1240:{minimumCommonGToGuaranteeAnyBroadTwoEditionAlternate:21,pairwiseCommonGThresholdsInOrderZL_IT_ZL_RF_IT_RF:pairGuarantee,allThreeAlternateNotGuaranteedEvenAtMaxCommonG:true,conditionalAtHypotheticalG35:{ifAllThreePositiveCountZero:0,atLeastTwoPositiveLowerBound:Math.max(0,broad[35].lo.reduce((a,b)=>a+b,0)-35),unconditionalAtLeastTwoLowerBound:broad[35].atLeastTwo[0]}},
 C1241:{smallMaxCommonG:57,smallTwoEditionUpperBoundAtMost:1,smallAllThreePositives:0,firstSevenProposalComparatorMatches:0},
 C1242:{requiredButNotArchivedScalar:'number of common comparison-eligible editorial face IDs',actualMatchingAlternativeIDsObserved:false,postHocReferenceSelection:true},
 C1243:{botanicalOrManuscriptReadingEstablished:false,originalImagesOrTranscriptionsAccessed:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

'use strict';
const x={candidateIndices:77,unmaskedTrueSingletons:47,unmaskedWrongSingletons:[1,5],odd:[39,26,4],even:[38,21,1],oldEEmpty:32,possibleK:[0,1,2],originalSEmpty:7,maskedUpperTrueSingletons:55};
function f(n){let y=1n;for(let i=2n;i<=BigInt(n);i++)y*=i;return y;}
const unmasked=x.unmaskedWrongSingletons.slice().reverse().map(n=>x.candidateIndices-x.unmaskedTrueSingletons-n);
const parity=[x.odd,x.even].map(([n,c,w])=>n-c-w);
const masked=x.possibleK.map(k=>{
 const sameEEmpty=[15,9-k,1+k,7];
 const forcedAbstain=sameEEmpty[1]+sameEEmpty[3],forcedOdd=6-k,forcedEven=10;
 if(sameEEmpty.reduce((a,b)=>a+b,0)!==x.oldEEmpty||forcedOdd+forcedEven!==forcedAbstain)throw Error('archived margins');
 return {k,sameEEmpty,forcedAbstain,forcedOdd,forcedEven,maximumSingletonResponses:x.candidateIndices-forcedAbstain};
});
const guaranteedMasked=Math.min(...masked.map(z=>z.forcedAbstain)), mOdd=Math.min(...masked.map(z=>z.forcedOdd)), mEven=Math.min(...masked.map(z=>z.forcedEven));
const M=Math.max(...masked.map(z=>z.maximumSingletonResponses));
const optionalUnmaskedRemain=unmasked[0]-x.originalSEmpty;
if(unmasked.join()!=='25,29'||parity.join()!=='9,16'||guaranteedMasked!==14||M!==63||optionalUnmaskedRemain!==18)throw Error('bounds');
const out={
 C1272:{score:'one per assigned singleton target, zero for abstaining rows',permutationsWithinAbstentionsTieAtIdentity:true,actualPhysicalOrderInferred:false},
 C1273:{unmaskedAbstentionBounds:unmasked,basicTiedUnmaskedAssignments:f(unmasked[0]).toString(),strongerTiedUnmaskedAssignments:(BigInt(unmasked[0])*f(x.candidateIndices-x.unmaskedTrueSingletons-1)).toString(),minimumOddEvenAbstentions:parity,basicParityPreservingTiedUnmaskedAssignments:(f(parity[0])*f(parity[1])).toString(),strongerParityPreservingTiedUnmaskedAssignments:(BigInt(parity[0])*f(x.odd[0]-x.odd[1]-1)*BigInt(parity[1])*f(x.even[0]-x.even[1]-1)).toString()},
 C1274:{conditionalMaskedEEmptyStatesAndAbstentions:masked,guaranteedMaskedAbstentions:guaranteedMasked,basicTiedMaskedAssignments:f(guaranteedMasked).toString(),strongerTiedMaskedAssignments:(BigInt(guaranteedMasked)*f(x.candidateIndices-x.maskedUpperTrueSingletons-1)).toString(),basicParityPreservingTiedMaskedAssignments:(f(mOdd)*f(mEven)).toString(),strongerParityPreservingTiedMaskedAssignments:(BigInt(mOdd)*f(39-31-1)*BigInt(mEven)*f(38-24-1)).toString()},
 C1275:{maskedCorrectPlusWrongSingletonUpperBound:M,ifMaskedCorrectSingletonsReach55WrongSingletonsAtMost:M-x.maskedUpperTrueSingletons,actualMaskedScoreUnknown:true},
 C1276:{hypotheticalThirdFallbackOnlyOnOriginalSEmptyMaximumPositions:x.originalSEmpty,minimumRemainingUnmaskedAbstentionsAfterSuchFallback:optionalUnmaskedRemain,basicTiedAssignmentsEvenThen:f(optionalUnmaskedRemain).toString(),strongerTiedAssignmentsEvenThen:(BigInt(optionalUnmaskedRemain)*f(x.candidateIndices-x.unmaskedTrueSingletons-x.originalSEmpty-1)).toString(),thirdFallbackActuallyExecuted:false},
 C1277:{permutationTiesNotPhysicalOrders:true,independentManuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

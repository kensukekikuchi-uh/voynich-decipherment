'use strict';

const analyze = function () {
  // From C334, rows P=0,1; columns F=1,2.
  const joint=[[5,2],[1,7]], exactDeletionCounts=[[3,5],[6,2]];
  const cuts=9, transferableCuts=3, total=15;
  const less=(mult,p,q,target)=>mult*p<q*target;
  const ranges=[[0,1,1,6,1,12],[1,6,1,3,1,6],[1,3,1,1,1,3],[1,1,null,null,1,1]];
  const bands=ranges.map(([lowN,lowD,highN,highD,p,q])=>{
    const lows=[], highs=[];
    for(let t=0;t<=2;t++){
      const f1=(5-t)*Number(less(3,p,q,1))+t*Number(less(6,p,q,1));
      const f2zero=t*Number(less(3,p,q,2))+(2-t)*Number(less(6,p,q,2));
      lows.push(f1+f2zero+joint[1][1]*Number(less(transferableCuts,p,q,1)));
      highs.push(f1+(joint[0][1]+joint[1][1])*Number(less(1,p,q,1)));
    }
    return {lower:[lowN,lowD],lowerInclusive:lowN!==0,upper:highN===null?null:[highN,highD],
      strictImprovementCountOuterBounds:[Math.min(...lows),Math.max(...highs)]};
  });
  const stats={
    C942:{ambiguousSlotCases:total,commonCutCount:cuts,pooledToFixedJoint:joint,exactDeletionCounts,
      perCaseUnitScoreMinimumUnchangedAtBoundaryUnitPrice:true,newCombinedExactOptimizationRun:false},
    C943:{pooledOneAndFixedTwoCases:7,minCutsToOneReplacementBounds:[1,transferableCuts],
      numberOfExistingExactThreeCutScenarios:5,knownLetterExactThreeCutScenarios:5,knownLetterExactScenariosAllCutBudgets:7,novelLetterScenarioPooledReplacementMinimum:1,sameCutsAndMapWithinOneReplacementAcrossAllSlotCases:true,
      thresholdForGuaranteedStrictImprovement:{rational:[1,transferableCuts],strictlyBelow:true}},
    C944:{bands,outerBoundsInsideRangeNotMeasured:true,boundaryPriceZeroExcluded:true},
    C945:{controlFamily:{globalRelabelings:18,otherExchanges:210,allExchanges:228},
      allCasesMaximumCostAtMostTwoEveryControlForPriceAtMost:[1,cuts],fixedBoundaryPassCount:18,
      weightedScorePassCountAtPositivePriceAtMostOneNinth:228,originalAndGlobalRelabelingsGuaranteedAllCasesAtMostTwoForPriceAtMost:[1,transferableCuts],minimumFixedCostThreeControls:129,weightedPassCountBoundsForPriceAboveOneAtMostTwo:[18,99],passCountForPriceAboveTwo:18,fullWeightedRankEqualityDemonstrated:false},
    C946:{anyStrictImprovementAtBoundaryUnitPrice:false,minimumDistinctLabelledKnownAlphabetMapsEachWithTransferableThreeCutWitness:5,minimumDistinctLabelledKnownAlphabetMapsEachWithTransferableAtMostSixCutWitness:7,noNewEvaluationOnASeparateExample:true,
      noActualCaseSpecificMixedCutMinimumRecovered:true,originalDataRead:false,manuscriptReadings:0}
  };
  if(JSON.stringify(bands.map(x=>x.strictImprovementCountOuterBounds))!==JSON.stringify([[14,14],[12,14],[0,9],[0,0]]))
    throw new Error('threshold arithmetic');
  return stats;
};
process.stdout.write(JSON.stringify(analyze()) + '\n');

'use strict';

const analyze = function () {
  const input={
    V:[{edition:"ZL",matched:330,main:837,independent:515},{edition:"IT",matched:329,main:815,independent:501},{edition:"RF",matched:330,main:869,independent:505}],
    U:[{edition:"ZL",matched:330,main:976,independent:548},{edition:"IT",matched:330,main:879,independent:509},{edition:"RF",matched:330,main:885,independent:505}]
  };
  const factorial=[1n];
  for(let i=1;i<=330;i++) factorial[i]=factorial[i-1]*BigInt(i);
  const cap=(m,g)=>factorial[g]**BigInt(Math.floor(m/g))*factorial[m%g];
  const out=[];
  for(const [branch,rows] of Object.entries(input))
    for(const {edition,matched,...ks} of rows)
      for(const [witness,k] of Object.entries(ks)){
        const t=2n**BigInt(k);
        const minimumActive=factorial.findIndex(a=>a>=t);
        let minimumLargest=2;
        while(cap(matched,minimumLargest)<t) minimumLargest++;
        let conditionalActive=minimumActive;
        while(cap(conditionalActive,minimumLargest)<t) conditionalActive++;
        if(minimumActive>matched||conditionalActive>matched||factorial[minimumActive-1]>=t||
           cap(matched,minimumLargest-1)>=t||cap(conditionalActive-1,minimumLargest)>=t)
          throw Error('bound computation');
        out.push({branch,edition,witness,k,matched,minActiveIntervals:minimumActive,
          minLargestExchangeGroup:minimumLargest,
          minActiveIfLargestEqualsThatLowerBound:conditionalActive});
      }
  const exactAnchorBounds=out.map(row=>{
    const {branch,edition,witness,k,matched,minActiveIntervals,minLargestExchangeGroup:g}=row;
    const threshold=2n**BigInt(k),base=minActiveIntervals-1;
    const maxProductByBudget=(budget)=>factorial[g]**BigInt(Math.floor(budget/(g-1)))*factorial[budget%(g-1)+1];
    let anchored=base;
    while(maxProductByBudget(anchored)<threshold) anchored++;
    const smallestPackedRows=anchored+Math.ceil(anchored/(g-1));
    if(smallestPackedRows>matched||maxProductByBudget(anchored-1)>=threshold)
      throw Error('packed exact-anchor lower bound');
    return {branch,edition,witness,minimumExactIntervalAnswers:base,
      minimumExactIntervalAnswersIfLargestGroupEqualsItsLowerBound:anchored};
  });
  return {
    C950:{rows:330,referenceEntries:359,partiallyInjective:true,referenceSequenceOrderRequired:false,
      knownMatchedAssignmentsAtFixedWitness:out.map(({branch,edition,witness,k,matched})=>({branch,edition,witness,k,matched}))},
    C951:{tables:out,minActiveBoundsIndividualNotJoint:true},
    C952:{smallestMinimumActiveAcrossSeparateIndependentWitnesses:Math.min(...out.filter(x=>x.witness==="independent").map(x=>x.minActiveIntervals)),
      orbitHasDistantMemberForAnyPartialInjectiveCenterOnSamePartition:true,
      orbitDiameterAndRadiusOverPartialInjectiveCentersEqualActualActiveRowCount:true,countUnassignedAsDistinctRowValue:true,
      usedReferenceSetForcedToChange:false},
    C953:{maximumGroupBoundUsesMatchedRowsRatherThanTotalIntervals:true,
      conditionalTableUsesMaxGroupExactlyItsLowerBound:true,conditionalCapAttainedHistorically:false},
    C954:{sourceWitnessPartitionsJoined:false,actualActiveRowsOrGroupMembershipRead:false,
      synonymsAndEqualContentNotEvaluated:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0},
    C955:{exactAnswerBudgetAssumesCorrectAnswerInTheExchangeOrbit:true,
      answerType:"one interval and its exact reference index",
      exactAnswerBudgetForKnownGroupSizes:"sum(g_i - 1)",minimumAcrossSeparateIndependentWitnesses:Math.min(...exactAnchorBounds.filter(x=>x.witness==="independent").map(x=>x.minimumExactIntervalAnswers)),actualOracleAvailable:false},
    C956:{exactAnchorBounds,maxKnownGroupBoundConditional:true,indexAnswersNotIndependentHistoricalReadings:true}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');

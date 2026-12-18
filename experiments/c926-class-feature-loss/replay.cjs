'use strict';

const analyze = function () {
  const totals={B:19,C:2,H:127,P:16,S:24,T:6};
  const q=["BT/M","CT/N","HT/A","HT/H"];
  const enumerate=[];
  for(let b=1;b<=totals.T;b++) for(let c=1;c<=totals.T;c++)
    for(let a=1;a<=totals.T;a++) for(let h=1;h<=totals.T;h++){
      const remaining=totals.T-b-c-a-h;
      if(remaining>=0) enumerate.push({b,c,a,h,remaining});
    }
  const bounds=x=>[Math.min(...x),Math.max(...x)];
  const htPair=Array.from(new Set(enumerate.map(x=>[x.a,x.h].join(',')))).sort().map(x=>x.split(',').map(Number));
  const both=enumerate.filter(x=>x.a>=2&&x.h>=2);
  const maxCyclesGroupElimination=bounds(htPair.flatMap(([a,h])=>[1,Math.min(a,h)]));
  const values={
    C926:{classTotals:totals,twoClassCellQuireSupports:["BT/M","CT/N","HP/O","HT/A","HT/H"],
      mandatoryTGroups:q,TGroupAllocationsBeforeAnyUnusedTDistribution:enumerate.length,HTOrderedTPairs:htPair,
      TCombinedInHTBounds:bounds(enumerate.map(x=>x.a+x.h)),TOutsideAllFourMandatoryGroups:bounds(enumerate.map(x=>x.remaining))},
    C927:{maxMandatoryGroupsWithTwoOrMoreTFaces:Math.max(...enumerate.map(x=>[x.b,x.c,x.a,x.h].filter(n=>n>=2).length)),
      uniqueMandatoryAllocationWithBothHTTGteTwo:both.map(({b,c,a,h,remaining})=>[b,c,a,h,remaining]),
      anyCTTReplicatedSimultaneouslyWithBothHTTGteTwo:both.some(x=>x.c>=2),
      CClassTotal:totals.C,CPresentOnlyOneMixedCell:"CT/N"},
    C928:{cycleNeededGroups:["H/A","T/A","H/H","T/H"],fewestFaceLevelMissingValuesThatCouldBreakUniqueCycleBounds:maxCyclesGroupElimination,
      canPersistAgainstAnyOneMissingFaceIfAllFourGroupsHaveAtLeastTwo:true,
      TRequirementForThatRobustnessOnly:[[2,2]],HGroupSizesObserved:false,observedFeature:false},
    C929:{strictTrainSupportZL:true,strictHeldPair:"HP/O",strictHeldPairs:3,strictControlFitPerformed:false,
      HPCrossClassPathAfterEntireOExcluded:false,HPEstimableAfterOExclusionInClassPlusCellMeanModel:false,
      HPBeingEstimatedByADifferentModelNotRuledOut:true},
    independentlyVerifiedManuscriptReadings:0,originalDataRead:false
  };
  if(enumerate.length!==15 || htPair.length!==6 || maxCyclesGroupElimination.join(',')!=='1,2'||both.length!==1) throw Error('counts mismatch');
  return values;
};
process.stdout.write(JSON.stringify(analyze()) + '\n');

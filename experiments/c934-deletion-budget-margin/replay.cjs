'use strict';

const analyze = function() {
  const rows=[
    {edition:"ZL",N:31585,S:1291,D:1700},
    {edition:"IT",N:33455,S:1291,D:1761},
    {edition:"RF",N:33002,S:1291,D:1916}
  ];
  const pct=(d,N)=>+(100*d/(N+d)).toFixed(9);
  const budget=(N,a,b)=>Math.floor(a*N/(b-a)); // exact on these small integers
  const data={C934:[],C935:[],C936:[]};
  for(const {edition,N,S,D} of rows) {
    const maxD5=budget(N,5,100),maxD3=budget(N,3,100),delta=19*D-N;
    data.C934.push({edition,N,SLower:S,DLower:D,atMostFivePercentDeletionCap:maxD5,
      DLowerBoundDeletedGroupsAboveCap:D-maxD5,DLowerRatePercent:pct(D,N)});
    const a=delta,b=D-maxD5;
    // Perturb the archived discrete arguments, never the unseen editing process itself.
    data.C935.push({edition,
      firstLargerNWithDProofNoLongerStrict:N+a,minimumNIncreaseLFixed:a,
      firstSmallerDLowerWithProofNoLongerStrict:D-b,minimumLowerBoundDecreaseNFixed:b,
      combinedFirstLossBoundary_a_plus_19b:delta,maxProvenNIncreaseWithFixedLower:a-1,
      maxProvenLowerDecreaseWithFixedN:b-1,
      exactEqualityAtMinDenominatorIncrease:20*D===(N+a+D)});
    data.C936.push({edition,SCommonEditorialCaseNumberUsedNotIndependentVotes:25642,
      SLowerRatePercent:pct(S,N),maxDAtThreePercent:maxD3,
      SLowerBoundDeletedGroupsAboveThreePercentCap:S-maxD3,
      fivePercentCapSlackAboveSLower:maxD5-S,minIncreaseInProvedSBoundToExcludeFivePercent:maxD5+1-S,
      actualFivePercentFeasibleInS:null,mappedPhysicalLocationsAvailable:false});
    if(pct(D,N+a)!==5||N+a-1>=19*D||D-b>maxD5||D-b+1<=maxD5||S<=maxD3)
      throw new Error('integer threshold disagreement');
  }
  return {...data,archivedLowerBoundsOnly:true,originalDataRead:false,manuscriptReadings:0};
};
process.stdout.write(JSON.stringify(analyze()) + '\n');

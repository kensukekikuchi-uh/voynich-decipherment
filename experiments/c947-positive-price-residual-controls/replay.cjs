'use strict';

const analyze = function() {
  const factorial=n=>Array.from({length:n},(_,i)=>i+1).reduce((a,b)=>a*b,1);
  const patterns=[];
  const rec=(left,max,soFar)=>{
    if(!left){if(soFar.reduce((p,n)=>p*factorial(n),1)===72) patterns.push(soFar);return;}
    for(let x=Math.min(left,max);x>=1;x--) rec(left-x,x,[...soFar,x]);
  };
  rec(10,10,[]);
  const maxLengthMultiplicity=Math.max(...patterns.flat());
  const minLengthForWords=n=>Array.from({length:n},(_,i)=>Math.floor(i/maxLengthMultiplicity)+1).reduce((a,b)=>a+b,0);
  const maxKnownEndGroups=36-minLengthForWords(5);
  const terminalOptions=[];
  for(let a=1;a<=maxKnownEndGroups;a++) for(let b=a;b<=maxKnownEndGroups-a;b++)
    if(a*b>=205) terminalOptions.push({a,b,crossPotential:a*b,allowedCollisions:a*b-205});
  const minKnownCentralSingletonsIfExtreme=2, minAllowedPairsPerSuchCentralSingleton=Math.min(...terminalOptions.map(x=>x.a));
  const minOverlapLossOne=5-1; // if extreme, terminal pair lengths sum to at least five
  const minOverlapLossTwoInOnePair=2*(minOverlapLossOne+1-2);
  const contradictions=terminalOptions.map(({a,b,crossPotential,allowedCollisions})=>{
    if(allowedCollisions>=minOverlapLossTwoInOnePair || allowedCollisions>=2*minOverlapLossOne) throw Error('collision check');
    const overlapPairLengthMaximum=allowedCollisions+1;
    const pairsAtOtherPortion=29-overlapPairLengthMaximum;
    return {terminalGroupCounts:[a,b],crossPotential,allowedCollisions,
       enoughForTwoCentralWordsToContributeAtLeast:minKnownCentralSingletonsIfExtreme*Math.min(a,pairsAtOtherPortion)};
  });
  if(patterns.length!==1||patterns[0].join(',')!=='3,3,2,1,1'||minLengthForWords(5)!==7||minLengthForWords(6)!==9||
    minAllowedPairsPerSuchCentralSingleton!==13||contradictions.length!==2||
    contradictions.some(x=>205+x.enoughForTwoCentralWordsToContributeAtLeast<=228)) throw Error('bound arithmetic');
  const C947={sourceCount:10,lengthPreservingBijections:72,possibleLengthMultiplicityPatterns:patterns,
    totalCharactersPerSide:36,chosenExactCommonCutsRemoved:3,remainingBlockCount:7,
    maxAdditionalCutsForExchangeNotBetweenOuterBlocks:5};
  const C948={allControls:228,terminalCrossSwapCountUpperBound:204,extremeCandidates:contradictions,
    centralMinCharactersForFiveWords:minLengthForWords(5),centralMinCharactersForSixWords:minLengthForWords(6),
    minimumKnownCentralSingletonsInExtreme:minKnownCentralSingletonsIfExtreme,
    oneOverlapPairMinimumInvalidChoices:minOverlapLossOne,twoSharedLettersInOneOverlapPairMinimumInvalidChoices:minOverlapLossTwoInOnePair,
    smallestCountWithExtremeTerminalSwapsAndCentralControls:205+2*minAllowedPairsPerSuchCentralSingleton};
  const C949={maxBoundaryPriceForLowerBound:[1,8],minimumPassCount:228-204,
    globalRelabelingControlCount:18,minimumOtherExchangeControlCount:228-204-18,
    exactAcceptedTotalAndIdentitiesKnown:false,actualRepairWitnessRead:false,
    independentlyVerifiedManuscriptReadings:0,originalDataRead:false};
  return {C947,C948,C949};
};
process.stdout.write(JSON.stringify(analyze()) + '\n');

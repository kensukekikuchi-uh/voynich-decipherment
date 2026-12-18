'use strict';

const analyze = function(){
  const alphabet=26, r1Admitted=26, totalR1=29, standingFloorOne=6,standingFloorFive=5, sharedEndOnly=1;
  return {
    C1019:{r1ComparableLabelsInV:r1Admitted,r1NumberedStarPositions:totalR1,floor1OldPairsPassingHeldHV:standingFloorOne,
      floor1OldPairsNotContradictedIncludingUnexposed:standingFloorOne+1,
      strictFloor5OldPairsPassingHeldHV:standingFloorFive,
      floor5OldPairsNotContradictedIncludingUnexposed:standingFloorFive+1,sharedEndOnlyCandidateAmongThesePairs:sharedEndOnly},
    C1020:{sameCanonicalR1RecordPin:true,sameCompleteSLabelGateBeforeDotSplit:true,
      C287R1TerminalWordsIncludedInC323HeldV:true,allR3RecordsCrosswalked:false,historicalReplayExecuted:false},
    C1021:{maxPossibleDistinctASCIIEndSymbols:alphabet-(standingFloorOne+1),
      minR1ExceptionsIfOrdinalEncodedInjectivelyByExactlyLastCharacter:r1Admitted-(alphabet-(standingFloorOne+1)),
      alternateUsingOnlyFloor5NoncontradictedPairs:r1Admitted-(alphabet-(standingFloorFive+1)),
      ifSharedEndOnlyYUnattestedAtR1EndAdditionalExceptionLowerBound:1,
      actualAlphabetAtR1EndKnown:false},
    C1022:{maxPossibleDistinctASCIIAtAnyNonfinalPositionInTerminalWord:alphabet-sharedEndOnly,
      minR1ExceptionsIfOrdinalEncodedInjectivelyByOneFixedEarlierSlotWithinTerminalWord:r1Admitted-(alphabet-sharedEndOnly),
      tooShortTerminalWordCountsAsUnavailableSlot:true,
      lowerBoundWithSKnownShortTerminalWords:"max(1,s), not a sum"},
    C1023:{allowsOtherTextOutsideDesignatedSingleCharacterSlot:true,requiresInjectiveOrdinalCodingAtSlot:true,
      jointCrossPanelRuleCannotRescueLocalCapacityShortfall:true,anyActualOrdinalAssignmentVerified:false},
    C1024:{minimalExtraSlotSummary:"count of distinct observed values on the same frozen slot and admitted cohort",
      multiCharacterCodesOrDifferentAlphabetsNotRejected:true,visibleGlyphsOrSemanticLabelsIdentified:false,
      originalDataRead:false,independentlyVerifiedManuscriptReadings:0}
  };
};
const variable = function(){
  function matching(a){
    const owner=new Map();
    function gain(i,seen){
      for(const x of new Set(a[i])){
        if(seen.has(x))continue;
        seen.add(x);
        if(!owner.has(x)||gain(owner.get(x),seen)){
          owner.set(x,i);return true;
        }
      }
      return false;
    }
    let count=0;
    for(let i=0;i<a.length;i++) count+=Number(gain(i,new Set()));
    return count;
  }
  const synthetic=["a","aa","bc",..."defghijklmnopqrstuvwxyz"], letters=new Set(synthetic.join(""));
  if(synthetic.length!==26||letters.size!==26||matching(synthetic)!==25)throw Error('matching fixture');
  return {
    C1025:{abstractFeasibilityTest:"maximum matching of admitted labels to eligible letters occurring in its terminal word",
      allTwentySixLettersNecessaryForZeroExceptionsAtTwentySixLabels:true,
      allLettersObservedNotSufficient:true,artificialFixture:{labels:26,letters:26,maximumMatching:25}},
    C1026:{nonfinalOnlyEligibleCharsToAssignIfNoExceptions:7,
      minMultiCharacterTerminalWordsNeededForNoExceptions:7,
      ifQLabelsHaveTerminalWordsExposingAnyOfTheseSevenThenExceptionsAtLeast:"max(0,7-Q)"},
    C1027:{ifUnexposedCandidateAbsentInHeldVThenAtLeastOneExceptionEvenAtVariableSlot:true,
      whichWitnessHasUnexposedStandingRoleMissingKnown:false,
      whenAvailableMissingLettersAlsoBoundExceptions:true},
    C1028:{actualAssignmentGraphAvailable:false,newObservedRankOrWord:false,originalDataRead:false}
  };
};
process.stdout.write(JSON.stringify({...analyze(),...variable()}) + '\n');

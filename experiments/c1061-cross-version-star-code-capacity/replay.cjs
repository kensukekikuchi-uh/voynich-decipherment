'use strict';
const d={"r1Occupancy":[1,3,1,24,0],"r1PossibleTwoVersionPair":["HU","HV","UV"],"counts":{"H":26,"U":25,"V":26},"heldFloor1":[1,1,6,0],"heldFloor5":[1,1,5,0],"u":[1,1,5,0],"ur":[1,6,0,0],"cf":[1,0,6,6],"all":[2,5,0,0]};
const eligibleAny=d.r1Occupancy.slice(1).reduce((a,b)=>a+b,0);
const sites=d.r1Occupancy.reduce((a,b)=>a+b,0);
const hvOnly=d.r1PossibleTwoVersionPair.map(pair=>{
 const common=d.r1Occupancy[3]+Number(pair==='HV');
 const u=d.counts.H+d.counts.V-common;
 return {pair,comparableHV:common,eligibleForChoiceHV:u,r1SitesCoveredOnlyByU:eligibleAny-u,
 minimumExceptionsAmongHVUsingEndOnly:u-(26-d.heldFloor1[1]-d.heldFloor1[2]),
 minimumExceptionsAmongHVUsingAnyASCII:u-26,
 minimumExceptionsAllowingUFallbackAtPreviouslyUnadmittedOnly:eligibleAny-(26-d.heldFloor1[1]-d.heldFloor1[2])-(eligibleAny-u)};
});
const retained = new Set();
for(let hvContr=0;hvContr<7;hvContr++)for(let uc=0;uc<7;uc++)for(let cfc=0;cfc<7;cfc++){
 if(new Set([hvContr,uc,cfc]).size!==d.all[0])continue;
 retained.add(7-new Set([hvContr,uc]).size);
}
const retainedCounts=[...retained].sort((a,b)=>a-b);
if(d.heldFloor5[0]!==1||d.u[0]!==1||d.ur[0]!==1||d.cf[0]!==1||d.all[0]!==2||retainedCounts[0]!==5)throw Error('frozen pair margins');
const endBounds=retainedCounts.map(x=>({commonNoncontradictedComparedPairs:x,cap:26-x,minExceptions:eligibleAny-(26-x)}));
const output={
 C1061:{r1NumberedPositions:sites,usableViaAtLeastOneOfHUV:eligibleAny,unadmitted:sites-eligibleAny,HAndVAdmitted:d.counts,onlyTwoVersionSiteFromThesePairs:d.r1PossibleTwoVersionPair},
 C1062:{allowsAnyCharacterAtAnyPositionOfAnyAdmittedHUVLabel:true,asciiAlphabetSize:26,anyPositionSingleCharacterMinimumExceptions:eligibleAny-26,notAssumingSameOrdinalCodeOnOtherPanels:true},
 C1063:{sameGateCaseAndPinsR1Only:true,HVUnionAnonymousAlternatives:hvOnly,sevenStandingTypesAbsentFromAnyHEndingOrVEnding:d.heldFloor1[1]+d.heldFloor1[2],maximumSharedHVEndAlphabet:26-d.heldFloor1[1]-d.heldFloor1[2],ifHVoracleMustCoverAllHUVEligibleUsingHVOnlyAtLeastExceptions:eligibleAny-(26-d.heldFloor1[1]-d.heldFloor1[2])},
 C1064:{heldFloorFivePossibleJointNoncontradictedPairsForHUV:retainedCounts,commonSittingLetter:true,additionalVersionsNotIndependentInkEvidence:true,wholeHUVEndAlphabetAndExceptionBounds:endBounds},
 C1065:{nonfinalPositionWithinTerminalWordAlphabetAtMost:25,minimumExceptionsEvenIfNonfinalPositionAndEditionVary:eligibleAny-25,notAnExactBoundAtAnEarlierWholeLabelWordBoundary:true},
 C1066:{missingR1PositionTreatedAsUnscored:true,actualAlphabetPerSiteAndOptimumKnown:false,exactRankOrPhysicalGlyphKnown:false,manuscriptVerifiedReadings:0,sourceFree:true}
};
process.stdout.write(JSON.stringify(output)+'\n');

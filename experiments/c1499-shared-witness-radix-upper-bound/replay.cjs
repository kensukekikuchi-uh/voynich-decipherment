'use strict';
const range=n=>Array.from({length:n},(_,i)=>i);
function cap(b,miss){
 const a=new Set(range(29).filter(i=>!miss.includes(i)).map(i=>i%b));
 return a.size<=19;
}
const ff={};
for(const b of [19,20,21,22]){
 let singleton=0,pairs=0;
 for(let i=0;i<29;i++){
  singleton+=cap(b,[i]); for(let j=i+1;j<29;j++)pairs+=cap(b,[i,j]);
 }
 const HV=pairs*27*26*2*25, otherEach=singleton*28*27*26*25/2;
 ff[b]={commonMissingSinglePatterns:singleton,commonMissingPairPatterns:pairs,HVOnlyPairOccupancy:HV,HUOrUVEach:otherEach,total:HV+2*otherEach};
}
const out={
 C1499:{admittedByHAndV:[26,26],commonAdmittedPossible:[24,25],union:[27,28],maximumCommonUnadmitted:2,unitsAlphabetUnionUpper:19,baseUpperBothWitnesses:21},
 C1500:{b21RequiresOnlyPair:'HV',b21CommonUnadmittedCategories:['none admitted','U only'],bothMustBeDifferentSingletons:true,zeroBasedSingletonOffsets:[8,20]},
 C1501:{capacityOnlyOccupancyByBase:ff},
 C1502:{noActualRankEncodingOrGlyphReadingKnown:true,commonPhysicalOrdinalIsAnAssumption:true,HAndVShareDigitMapAssumed:true,UNotAutomaticallyCoveredByAlphabetBound:true,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

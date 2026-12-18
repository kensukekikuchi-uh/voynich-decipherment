'use strict';
function choose(n,k){if(k<0||k>n)return 0;let z=1;for(let i=1;i<=k;i++)z=z*(n-i+1)/i;return Math.round(z);}
const r={};
for(const b of [20,21,22]) {
 const z=[];
 for(const start of [0,1]){
  const table={}, lowerDigitSeen=[];
  for(let i=0;i<29;i++)for(let j=i+1;j<29;j++)for(let k=j+1;k<29;k++){
    let high=0;const units=new Set();
    for(let p=0;p<29;p++)if(p!==i&&p!==j&&p!==k){const n=start+p;high+=Math.floor(n/b);units.add(n%b);}
    if(units.size>19)continue;
    table[high]=(table[high]||0)+1;
    lowerDigitSeen.push([units.has(0),units.has(1)]);
  }
  z.push({start,observedHighOneCounts:table,unitsDigitZeroAlways:lowerDigitSeen.every(x=>x[0]),unitsDigitOneAlways:lowerDigitSeen.every(x=>x[1])});
 }
 r[b]=z;
}
const pair0={},pair1={};
for(let j=0;j<=2;j++){
 pair0['7 '+(2-j)]=choose(15,3)*choose(2,j)*choose(19,2-j);
 pair1['7 '+(2-j)]=choose(14,2)*choose(2,j)*choose(19,2-j);
 pair1['8 '+(3-j)]=choose(14,3)*choose(3,j)*choose(18,2-j);
}
const sum=x=>Object.values(x).reduce((a,b)=>a+b,0);
if(sum(pair0)!==95550||sum(pair1)!==95550)throw Error('same-start marginals');
const out={
 C1484:{r1ObservedRecords:26,completeTwoDigitSlotsNotObserved:true,r1HypotheticalRanges:r},
 C1485:{r1Base22Start0:{highOne:7,highZero:19,sharedHighDigitValuesAllObservedAtUnits:true},r1Base22Start1:{highOne:[7,8],highZero:[18,19],highDigitOneAlwaysAtUnits:true}},
 C1486:{r1AndR2Base22BothStart0:pair0,r1AndR2Base22BothStart1:pair1,eachStartAbstractMaskPairs:95550},
 C1487:{base22R1ObservedTerminalTypes:19,sharedKnownFinalOnlyCandidateMustAppearAtR1UnitsIfBase22:true,sameDigitMapCanNeverPlaceThatSymbolInAHigherObservedSlot:true,base22Start1IfUnitsZeroAbsentDigitZeroSymbolIsOneOfSevenExcludedTerminalTypes:true},
 C1488:{observedTensFrequencyKnown:false,meaningOrLocalOrdinalVerified:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

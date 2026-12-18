'use strict';
// Anonymous count constraints, no observed symbol identities or source input.
function bounds(){
 const rows=[];
 for(const binary of [false,true])for(const r1Start of [0,1])for(const joint of [49,50]){
    const canonicalNonzero= binary?15+8:28+r1Start;
    const exactMonoMatchLower=joint-20;
    rows.push({binary,r1Start,joint,canonicalNonzero,
      pureWordsTotalLower:48,
      minimumZeroStartsInV:48-canonicalNonzero,
      minimumZeroStartsAmongPairedV:Math.max(0,48-canonicalNonzero-(52-joint)),
      exactMonoMatchLower,minimumZeroStartsInExactMatched:Math.max(0,exactMonoMatchLower-canonicalNonzero),
      fiveLetterWordsRequiringSameFirstSymbol:binary?null:8});
 }
 return {rows,totalLeadingRunsAtLeastInScope:26,minimumLeadingZeroRepeatsInAllEightNonbinaryFive:[{bases:[3,3],n:1},{bases:[4,5],n:2},{bases:[6,26],n:3}],anyHistoricalFirstCharacterCountObserved:false};
}
console.log(JSON.stringify(bounds()));

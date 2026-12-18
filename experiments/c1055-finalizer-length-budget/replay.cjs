'use strict';
function range(lo,hi){return Array.from({length:Math.max(0,hi-lo+1)},(_,i)=>lo+i)}
function exactRange(B,E,L0,allowSilence) {
 const m=allowSilence?0:1;
 if(B<m+1||E<L0+1)return [];
 return range(5*m+1+L0,5*B+E-1);
}
function enumeration(B,E,L0,m){
 const out=new Set();
 for(const pre of range(4*m,4*B))for(const a of range(m,B))for(const b of range(a+1,B))for(const y of range(L0,E)){
  const x=y+(b-a);
  if(x<=E)out.add(pre+b+y);
 }
 return [...out].sort((x,y)=>x-y);
}
const minimal=(B,E,L0,allowSilence)=>{const v=exactRange(B,E,L0,allowSilence);return [v[0]??null,v.at(-1)??null]};
let checks=0;
for(let B=0;B<=7;B++)for(let E=0;E<=8;E++)for(const L0 of [0,1])for(const m of [0,1]){
 const got=enumeration(B,E,L0,m),want=exactRange(B,E,L0,m===0);
 if(JSON.stringify(got)!==JSON.stringify(want))throw Error('length envelope');
 for(let L=1;L<=44;L++){
  let cond=(L>=5*m+1+L0&&B>=m+1&&E>=Math.max(L0+1,L-5*B+1));
  if(got.includes(L)!==cond)throw Error('inverse bound');
 }
 checks++;
}
const output={
 C1055:{oldCommonPrefixLength:4,oldDistinctTerminalInputs:true,model:'one input character per step; same initial state; no lookahead; append-only'},
 C1056:{terminalConditionTakenFromC902:true,ifLongerTerminalEmissionIsShorterPlusD:'short-code trailer = D followed by long-code trailer',leastSuffixBudgetDifferenceBetweenArms:1,withSameTrailerLengthsImpossible:true},
 C1057:{nonerasingMinimumEmissionPerStep:1,requiredEmissionCapAtLeast:2,requiredTrailerCapAtLeast:'minimum trailer length + 1',exactTargetLengthInterval:'[6 + minimum trailer length, 5B + E - 1]',syntheticLengthBudgetCases:checks},
 C1058:{nonerasingFiveLetterOutputPossible:false,nonerasingCapB2E1: minimal(2,1,0,false),nonerasingBothTrailersPositiveB2E2:minimal(2,2,1,false),nonerasingBothPositiveWithE1:minimal(2,1,1,false)},
 C1059:{perStepSilenceAllowedMinimumEmissionLength:0,requiredEmissionCapAtLeast:1,exactTargetLengthInterval:'[1 + minimum trailer length, 5B + E - 1]',silenceAllowedB1E1:minimal(1,1,0,true),nonerasingMinimumTrailerCapAtGivenExactTargetLength:'max(min trailer length + 1, target length - 5B + 1) if emission cap and lower length feasible'},
 C1060:{freeStateTransitionAndTrailerAssumption:true,fullCodebookMayNeedAvailableCodewordsBeyondObservedAlternatives:true,actualOutputLengthKnown:false,actualOutputStringKnown:false,physicalReferentOrReadingConfirmed:false,rawInputRead:false}
};
process.stdout.write(JSON.stringify(output)+'\n');

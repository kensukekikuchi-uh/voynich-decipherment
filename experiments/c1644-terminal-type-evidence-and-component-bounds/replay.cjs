'use strict';
// Old fixed anonymous margins; enumeration ranges are illustrative completions.
function compute(){
 const N=[55,52],A=[58,55],allShared=36,allUnion=77,lowerVterminal=48;
 const branch=[49,50].map(j=>{
   const Smin=j-(5+10+5);
   const ranges={HType:[Smin,N[0]],VType:[lowerVterminal,N[1]],shared:[Smin,allShared],matchedDistinct:[Smin,allShared]};
   let extrema=Array.from({length:4},()=>[Infinity,-Infinity]);let n=0;
   for(let h=Smin;h<=N[0];h++)for(let v=lowerVterminal;v<=N[1];v++)
    for(let I=Math.max(Smin,h+v-allUnion);I<=Math.min(h,v,allShared);I++)
     for(let S=Smin;S<=I;S++){
       const E=N[0]+N[1]-h-v, F=E+I-S;
       const q=[E,F,I-S,allUnion-(h+v-I)];n++;
       q.forEach((x,i)=>{extrema[i][0]=Math.min(extrema[i][0],x);extrema[i][1]=Math.max(extrema[i][1],x);});
     }
   return {joint:j,Smin,ranges,neverTerminalH:[A[0]-N[0],A[0]-Smin],neverTerminalV:[A[1]-N[1],A[1]-lowerVterminal],
     terminalVNotInHAllAtLeast:lowerVterminal-allShared,
     anonymousTuples:n,conditionalSeparateExceptions:extrema[0],conditionalSharedExceptions:extrema[1],
     conditionalExtraSharedCost:extrema[2],allWordTypesUnusedTerminalInEither:extrema[3]};
 });
 return {admitted:N,allVocabulary:[...A,allUnion],nonterminalOnlyWitnessTypeMinimum:6,
   VMultiRecords:[1,4],HMultiRecordsAtLeast:2,branch,actualTerminalCountsOrGlyphsRecovered:false};
}
console.log(JSON.stringify(compute()));

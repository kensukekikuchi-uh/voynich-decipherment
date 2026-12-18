'use strict';
// Arithmetic of anonymous known-control margins; no body or token input.
function calculate(){
 const branches=[];
 for(let k=0;k<=2;k++){
  let all=0,best=0;
  for(let x=0;x<=9-k;x++)for(let y=0;y<=7;y++)for(let z=0;z<=15;z++)for(let v=0;v<=1+k;v++){
   if(x+y+z+v>12)continue;
   all++;best=Math.max(best,x+y);
  }
  branches.push({k,EemptyPartition:[15,9-k,1+k,7],tieCeiling:9-k,emptyCeiling:7,
    independentSumNotSharp:16-k,jointTieAndEmptyCeiling:best,totalCorrectCeiling:47+best,anonymousCountTuples:all});
 }
 const improvedWithOneNewWrong=[];
 for(let w=1;w<=5;w++)for(let r=0;r<=12;r++)if(w*r>47)improvedWithOneNewWrong.push([w,r]);
 return {scopeQueries:77,priorExactFirstCorrect:47,priorExactFirstWrongBounds:[1,5],outsideETrueBudget:12,branches,
    improvedWithOneNewWrong,impossibleToImproveWithAtLeastTwoNewWrong:5*12<2*47,
    actualCombinedFallbackResults:null};
}
console.log(JSON.stringify(calculate()));

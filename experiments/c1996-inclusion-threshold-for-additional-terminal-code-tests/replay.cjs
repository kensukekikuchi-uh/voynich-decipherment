"use strict";
function run(){
 const arms=[["U r1",25,6],["R r2",20,7]];
 return {scope:["63 individual-star addresses","X.1/X.2 excluded","R recorded only in r2"],strictInclusionObserved:false,arms:arms.map(([name,admitted,excluded])=>{
  const cap=26-excluded;
  return {name,admitted,excluded,maximumTestedEndingAlphabet:cap,minIncludedForAnyCapacityExclusion:cap+1,exceptionLowerIfFull:Math.max(0,admitted-cap),
  conditionalNonzeroCases:Array.from({length:Math.max(0,admitted-cap)},(_,j)=>[cap+j+1,j+1])};
 }),exposureFailureTreatedAsAContradiction:false,independentlyVerifiedReadingCount:0};
}
console.log(JSON.stringify(run()));

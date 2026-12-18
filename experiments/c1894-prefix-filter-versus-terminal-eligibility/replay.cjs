"use strict";
function run(){
 const n=77,data=[[1,13901,69872,5390,77],[2,13824,991,791,67],[3,13747,9,9,5],[4,13670,0,0,0]];
 let out=[];
 for(let i=1;i<data.length;i++){
  const [l,a,f,c,amb]=data[i-1], [len,b,g]=data[i];if(a-b!==n||g>f||len!==l+1)throw Error('inconsistent margins');
  const eligibility=Math.min(f-g,c+amb);
  out.push({from:l,to:len,singleStartsRemoved:a-b,totalFalseStartEdgesRemoved:f-g,eligibilityOnlyLossUpper:eligibility,continuedEligibleFalseStartEdgesAtLeast:f-eligibility,minFalseRejectedByNewPrefixConstraint:f-g-eligibility,maxFalseRejectedByNewPrefixConstraint:f-g});
 }
 return {referenceQueries:n,cleanNestedPrefixOnly:true,transitions:out,manuscriptReadingVerified:false};
}
console.log(JSON.stringify(run()));

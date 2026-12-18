"use strict";
const run = function run(){
 const rows=[[1,69872,5390,77,991,791],[2,991,791,67,9,9],[3,9,9,5,0,0]],n=77;
 function calculate(l,W,C,A,WN,CN){
  let p=-1,c=-1,mp=[],mc=[],cases=0;
  for(let m=1;m<=A;m++)for(let s=0;s<=Math.min(m,A-m);s++){
   if(s===0&&m!==A)continue;
   const B=m*(m-1)+s*(s-1),other=(A-m-s)+s*Math.max(1,s-1),L=Math.min(n,1+Math.floor((C-other)/m));
   if(B>W||B>C||L<Math.max(2,m))continue;
   const pmax=Math.min(W-WN,C+A,W-B,n*s+(m-s)*L);
   const cmax=Math.min(C-CN,C-B,n*s+(m-s)*(L-m));
   if(pmax>p){p=pmax;mp=[m,s,L];}
   if(cmax>c){c=cmax;mc=[m,s,L];}
   cases++;
  }
  if(p<0||c<0)throw Error("unavailable");
  return {from:l,caseCount:cases,falsePositionDecrease:W-WN,positionEligibilityLossUpper:p,signatureRequiredForPositionLower:W-WN-p,positionUpperBoundMaximizer:mp,falseChapterDecrease:C-CN,chapterEligibilityLossUpper:c,signatureRequiredForChapterLower:C-CN-c,chapterUpperBoundMaximizer:mc};
 }
 return {limitedToCleanPrefix:true,transitions:rows.map(v=>calculate(...v)),sharpnessEstablished:false};
};
console.log(JSON.stringify(run()));

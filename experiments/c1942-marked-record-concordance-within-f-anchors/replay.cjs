"use strict";
function run(){
 const triple=[[0,0],[1,0],[1,1],[3,1],[3,3]],pair=[[0,0],[1,0],[1,1]],bounds=s=>[Math.min(...s),Math.max(...s)];
 function fold(requireSharedRun){
  let values=new Set([0]);
  for(let i=0;i<8;i++){
   const choices=(i<6?triple:pair).filter(([r])=>!requireSharedRun||r===(i<6?3:1)),next=new Set();
   for(const key of values)for(const [r,l] of choices)next.add(key+21*r+l);
   values=next;
  }
  return {feasibleJointCounts:values.size,afterErasingMarkRange:bounds([...values].map(k=>k/21|0)),literalMarkedPairRange:bounds([...values].map(k=>k%21))};
 }
 return {matchedSameLengthSites:9,matchedFreferenceSites:8,HAndVMarkedComparedWithFOn:8,CMarkedComparedWithFOn:6,
  CHsameLengthComparisons:3,CVsameLengthComparisons:2,cleanCPresentButFailsAgainstBothHAndVAtFSupportingSites:2,forcedDifferentSameLengthCFRecordsAtFSupportingSites:2,
  markedToMarkedComparisonOpportunities:20,actualMarkedToMarkedEqualityObserved:false,arbitraryRunChoice:fold(false),
  ifAllSuccessfulMarksAtEachAnchorReferToSameRepeatedRun:fold(true),inkIdentityVerified:false};
}
console.log(JSON.stringify(run()));

'use strict';
// Anonymous aggregate calculation; no historic label text or positions.
function compute(){
  const Htypes=58,Vtypes=55,union=77,shared=Htypes+Vtypes-union;
  const differencesUpper=[5,10,5],cmpMultiSitesUpper=[0,0,2];
  const branches=[24,25].map(x=>{
    const joint=[x,18,7], total=joint.reduce((s,v)=>s+v,0), joint12=x+18;
    const vSingleJoint=joint.map((v,j)=>v-cmpMultiSitesUpper[j]), knownUniqueJoint=vSingleJoint.reduce((s,v)=>s+v,0);
    return {r1Joint:x,joint,total,vSingleJointLower:vSingleJoint,knownUniqueJointLower:knownUniqueJoint,
      terminalMismatchLowerAll:knownUniqueJoint-shared,terminalMismatchLowerR1R2:joint12-shared,
      terminalMismatchLowerR2:joint12-shared-differencesUpper[0],
      terminalMismatchUpperByPanel:differencesUpper};
  });
  return {allWordTypes:{Htypes,Vtypes,union,shared},VComparisonsWithDistinctWholeLabels:52,branches,
    exactTerminalMismatchCountObserved:false,physicalSiteOrGlyphVerified:false};
}
console.log(JSON.stringify(compute()));

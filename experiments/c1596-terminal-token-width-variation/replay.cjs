'use strict';
// Exhaust possible anonymous distributions of already counted length-five labels.
function widths(){
 const totals=[26,19,7], maxVmult=[1,1,2], five=8, out=[];
 const sum=x=>x.reduce((a,b)=>a+b,0);
 function allocations(cap,total) {
  const z=[];
  function go(i,r,so){if(i===cap.length){if(!r)z.push(so);return;}
   for(let v=0;v<=Math.min(cap[i],r);v++)go(i+1,r-v,[...so,v]);}
  go(0,total,[]);return z;
 }
 for(const h of [24,25]){
  const joint=[h,18,7];let cases=0,minVsingle=Infinity,minJointSingle=Infinity,minJointFive=Infinity,minJointNonFive=Infinity,minMixedFirstTwo=Infinity,minPooledNonfive=Infinity;
  for(let m1=0;m1<=maxVmult[0];m1++)for(let m2=0;m2<=maxVmult[1];m2++)for(let m3=0;m3<=maxVmult[2];m3++){
    const both=[joint[0],joint[1],joint[2]-m3],only=[totals[0]-joint[0]-m1,totals[1]-joint[1]-m2,0];
    for(const a of allocations([...both,...only],five)){
       cases++;const onlyFive=a.slice(3),bothFive=a.slice(0,3);
       minVsingle=Math.min(minVsingle,sum(both)+sum(only));
       minPooledNonfive=Math.min(minPooledNonfive,sum(both)+sum(only)-five);
       minJointSingle=Math.min(minJointSingle,sum(both));
       minJointFive=Math.min(minJointFive,sum(bothFive));
       minJointNonFive=Math.min(minJointNonFive,sum(both)-sum(bothFive));
       const mix=[0,1].filter(j=>bothFive[j]+onlyFive[j]>0&&bothFive[j]+onlyFive[j]<both[j]+only[j]).length;
       minMixedFirstTwo=Math.min(minMixedFirstTwo,mix);
    }
  }
  out.push({r1Joint:h,coAdmitted:sum(joint),compatibleCountTuples:cases,minVsingle,minPooledNonfive,minJointSingle,minJointFive,minJointNonFive,minMixedFirstTwo,
    maxVRepeatedTerminalOccurrenceSurplus:sum(totals)-minVsingle,lowerUniformWidthRecordExceptions:Math.min(five,minPooledNonfive),
    lowerUniformWidthRecordExceptionsWithinJoint:Math.min(minJointFive,minJointNonFive)});
 }
 return {observedFiveLetterSingleRecords:five,upperVMultiByPanel:maxVmult,admittedVbyPanel:totals,branches:out,identifiedPhysicalWidthOrGlyph:false};
}
console.log(JSON.stringify(widths()));

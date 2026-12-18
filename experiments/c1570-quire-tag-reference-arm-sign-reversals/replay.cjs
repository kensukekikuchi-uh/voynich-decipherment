'use strict';
// Fixed anonymous sign-count projection of C239–C242; no historical inputs.
const input=[{"edition":"ZL","fold":1,"raw":[2,1,0],"wide":[3,0,0],"face":[0,0,0],"wideRows":13,"faceRows":0,"wideAdjusted":0.601767203,"faceAdjusted":null},{"edition":"ZL","fold":2,"raw":[8,0,0],"wide":[7,1,0],"face":[2,1,0],"wideRows":56,"faceRows":12,"wideAdjusted":1.220274996,"faceAdjusted":1.71181777},{"edition":"IT","fold":1,"raw":[4,0,0],"wide":[4,0,0],"face":[0,3,0],"wideRows":53,"faceRows":5,"wideAdjusted":0.797173383,"faceAdjusted":-1.42735248},{"edition":"IT","fold":2,"raw":[8,1,0],"wide":[8,1,0],"face":[5,2,0],"wideRows":162,"faceRows":39,"wideAdjusted":1.415739029,"faceAdjusted":1.292534376},{"edition":"RF","fold":1,"raw":[4,0,0],"wide":[4,0,0],"face":[2,0,0],"wideRows":59,"faceRows":6,"wideAdjusted":0.764688751,"faceAdjusted":0.665161379},{"edition":"RF","fold":2,"raw":[8,1,0],"wide":[8,1,0],"face":[4,2,0],"wideRows":155,"faceRows":35,"wideAdjusted":1.177287766,"faceAdjusted":1.634176103}];
function enumerate(A,F){
 const total=A.reduce((x,y)=>x+y,0),b=[...F,total-F.reduce((x,y)=>x+y,0)],rows=[];
 function go(i,left,q){
  if(i===A.length){if(left.every(x=>!x))rows.push(q.map(r=>r.slice()));return;}
  function fill(j,rem,t){
   if(j===left.length){if(rem===0)go(i+1,left.map((x,k)=>x-t[k]),[...q,t]);return;}
   for(let k=0;k<=Math.min(rem,left[j]);k++)fill(j+1,rem-k,[...t,k]);
  }fill(0,A[i],[]);
 }go(0,b,[]);return rows;
}
function compute(input){
 let forced=0,possible=0;
 const out=input.map(x=>{
   const sum=z=>z.reduce((n,q)=>n+q,0);
   const M=sum(x.raw),W=sum(x.wide),F=sum(x.face);if(M!==W||F>W)throw Error('tag universe');
   const tbl=enumerate(x.wide,x.face);
   const rng=f=>{const z=tbl.map(f);return [Math.min(...z),Math.max(...z)];};
   const plusToMinus=rng(t=>t[0][1]), minusToPlus=rng(t=>t[1][0]);
   const anyReversal=rng(t=>t[0][1]+t[1][0]);
   const strict2PlusToMinus=[Math.max(0,x.raw[0]+x.wide[0]+x.face[1]-2*M),Math.min(x.raw[0],x.wide[0],x.face[1])];
   forced+=plusToMinus[0];possible+=plusToMinus[1];
   return {edition:x.edition,fold:x.fold,rawAndWideGroups:M,faceGroups:F,wideRows:x.wideRows,faceRows:x.faceRows,
     signTriples:{raw:x.raw,wide:x.wide,face:x.face}, anonymousTables:tbl.length,
     plusToMinus,minusToPlus,anyReversal,strict2PlusToMinus,
     groupDeletionOppositeIfArmsNonempty:x.wide[0]===M&&F>0&&x.face[1]===F,faceUnscored:F===0};
 });
 return {cells:out,sumOfSameTagPlusToMinusBoundsAcrossEditionFolds:[forced,possible],signedPhysicalGroupsIdentified:false};
}
console.log(JSON.stringify(compute(input)));

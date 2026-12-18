'use strict';
// Exact arithmetic on anonymous site counts and one artificial countermodel.
function verify() {
 const N=[29,24,10], commonMin=[24,18,7],diffSiteUpper=[5,10,5];
 const agreed=commonMin.map((m,i)=>m-diffSiteUpper[i]);
 const rows=[];
 for(let b=6;b<=26;b++){
   const maxOpp=N.map(n=>Math.max(...Array.from({length:b},(_,c)=>Array.from({length:n},(_,k)=>(2*k+c)%b===0).filter(Boolean).length)));
   let maxNonidentityR1=0;
   for(let a=0;a<b;a++)for(let t=0;t<b;t++)if(a||t){
     let z=0;
     for(let k=0;k<29;k++) if((a+t*k)%b===0)++z;
     maxNonidentityR1=Math.max(maxNonidentityR1,z);
   }
   rows.push({b,maxOpp,maxNonidentityR1,reverseNotExcluded:agreed.map((v,j)=>v<=maxOpp[j])});
 }
 const b=22;
 const omitH=new Set([7,8,10]),omitV=new Set([7,8,9]);
 const digits=n=>[Math.floor(n/b),n%b];
 const swap=x=>x===9?10:x===10?9:x;
 const H=[],V=[];
 for(let k=0;k<29;k++){
   const n=2*b+k, dH=digits(n), dV=digits(b*b-1-n).map(x=>swap(b-1-x));
   H.push(omitH.has(k)?null:dH);
   V.push(omitV.has(k)?null:dV);
 }
 const joint=H.map((h,i)=>h&&V[i]?[h,V[i]]:null).filter(Boolean);
 const ends=R=>new Set(R.filter(Boolean).map(x=>x[1]));
 const synthetic={b,oppositeRankSteps:true,independentMaps:true,witnessSizes:[H.filter(Boolean).length,V.filter(Boolean).length],joint:joint.length,
   sameFullTwoDigits:joint.filter(([x,y])=>x[0]===y[0]&&x[1]===y[1]).length,
   individualUnitCardinality:[ends(H).size,ends(V).size],jointUnitCardinality:new Set([...ends(H),...ends(V)]).size};
 return {jointAdmissionLower:commonMin,maxAnyLetterDisagreementSites:diffSiteUpper,minFullDottedAgreement:agreed,
    minR1AdjacentAgreementPairs:Math.max(0,2*agreed[0]-29-1),
    maximumNonidentityAgreementOverBases:Math.max(...rows.map(x=>x.maxNonidentityR1)),
    rows,synthetic,verifiedManuscriptReadings:0};
}
console.log(JSON.stringify(verify()));

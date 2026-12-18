'use strict';
// Finite anonymous ordinal-interval union test. No source data.
function study(){
 const lengths=[29,24,10], need=[25,18,5],comparedV=[26,19,7];
 function union(starts,mask){
  const U=new Set();for(let j=0;j<3;j++) if(mask&(1<<j))for(let i=0;i<lengths[j];i++)U.add(starts[j]+i);return U.size;
 }
 function analyze(starts){
  const hist=[];
  for(let mask=1;mask<=7;mask++){
    const d=need.reduce((a,v,j)=>a+((mask&(1<<j))?v:0),0),u=union(starts,mask);
    hist.push({mask,need:d,union:u,valid:u>=d});
  }
  return {starts,hist,feasible:hist.every(x=>x.valid)};
 }
 const thisRange=[0,1].flatMap(x=>[0,1].map(y=>({s1:x,s2:y,pureOverlapLower:43-union([x,y,0],3)})));
 const pairs={};
 for(const [i,j] of [[0,1],[0,2],[1,2]]){
   const pairUnion=need[i]+need[j],overlap=lengths[i]+lengths[j]-pairUnion;
   const target=[];
   for(let s=-40;s<=40;s++){
     const starts=[0,0,0];starts[j]=s;
     if(union(starts,(1<<i)|(1<<j))<pairUnion)target.push(s);
   }
   pairs[String(i+1)+String(j+1)]={overlapUpper:overlap,excludedRelativeStarts:target.length?[Math.min(...target),Math.max(...target)]:null};
 }
 let optimum=null,profiles=0,distinctStarts=0;
 for(let r=0;r<=30&&optimum===null;r++){
   for(let a=0;a<=r;a++)for(let b=0;b<=r;b++)for(let c=0;c<=r;c++){
     const s=[a,b,c];if(Math.min(...s)!==0||Math.max(...s)!==r||!analyze(s).feasible)continue;
     optimum=r;profiles++;distinctStarts+=Number(new Set(s).size===3);
   }
 }
 return {lengths,need,comparedV,pairs,restartPureOverlapLower:thisRange,minStartSpread:{optimum,profiles,distinctStarts},
  pairwiseNotSufficient:analyze([0,19,20]),oneOptimum:analyze([19,0,1]),
  noVerifiedRealRankAssignments:true};
}
console.log(JSON.stringify(study()));

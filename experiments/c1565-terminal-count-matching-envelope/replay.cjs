'use strict';
// Source-free matching-endpoint verification and anonymous arithmetic.
function margins(A,B,j){
 const n=A.reduce((x,y)=>x+y,0),m=B.reduce((x,y)=>x+y,0);
 const O=A.reduce((x,y,c)=>x+Math.min(y,B[c]),0);
 const peak=Math.max(0,...A.map((x,c)=>x+B[c]));
 return {low:Math.max(0,j-O), high:Math.min(j,n+m-peak), overlap:O};
}
function brute(A,B,j){
 const n=A.length,m=B.length;
 const values=new Set();
 function step(i,r,mask,s){
  if(r===0){values.add(s);return;}
  if(n-i<r)return;
  step(i+1,r,mask,s);
  for(let k=0;k<m;k++)if(!(mask&(1<<k)))step(i+1,r-1,mask|(1<<k),s+Number(A[i]!==B[k]));
 }
 step(0,j,0,0);return [...values].sort((a,b)=>a-b);
}
function tally(xs){const out=[0,0,0];for(const x of xs)out[x]++;return out;}
function words(maxLen,symbols){
 let out=[[]],layer=[[]];
 for(let n=1;n<=maxLen;n++){
  layer=layer.flatMap(xs=>Array.from({length:symbols},(_,j)=>[...xs,j]));out.push(...layer);
 }
 return out;
}
function verify(){
 const W=words(4,3);let checks=0,gapCases=0,partialGapCases=0;
 for(const a of W)for(const b of W)for(let j=0;j<=Math.min(a.length,b.length);j++){
  const x=margins(tally(a),tally(b),j),y=brute(a,b,j);
  if(x.low!==y[0]||x.high!==y[y.length-1])throw Error('endpoint');
  checks++;if(y.length!==x.high-x.low+1){gapCases++;if(j<Math.max(a.length,b.length))partialGapCases++;}
 }
 const observedScope=[{panel:1,n:26,m:26,j:24,u:5},{panel:1,n:26,m:26,j:25,u:5},{panel:2,n:20,m:19,j:18,u:10},{panel:3,n:9,m:7,j:7,u:5}];
 const oldImplications=observedScope.map(x=>{
   const minCountingOverlap=x.j-x.u;
   return {...x,minCountingOverlap,maxHistL1:x.n+x.m-2*minCountingOverlap,
     equalSizeCountingVariationAtMost:x.n===x.m?x.n-minCountingOverlap:null};
 });
 return {checks,gapCases,partialGapCases,noncontiguousCase:{n:2,m:2,j:2,margins:[1,1],possible:brute([0,1],[0,1],2)},
   hypothetical:[{A:[14,12],B:[14,12],j:25},{A:[21,5],B:[13,13],j:24},{A:[21,5],B:[13,13],j:25}].map(o=>({...o,...margins(o.A,o.B,o.j)})),
   oldImplications,actualEndCountsObserved:false};
}
console.log(JSON.stringify(verify()));

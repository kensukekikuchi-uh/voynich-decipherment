'use strict';
// Invented vectors encode presence in each of three distinct words.
const pop=x=>x.toString(2).replaceAll('0','').length;
function size(P,i){return P.filter(v=>v&(1<<i)).length;}
function inter(P,i,j){return P.filter(v=>(v&(1<<i))&&(v&(1<<j))).length;}
function cost(A,B){let best=Infinity;
 function tryMap(i,used,k){
  if(k>=best)return;
  if(i===A.length){best=k;return;}
  for(let j=0;j<B.length;j++)if(!(used&(1<<j)))tryMap(i+1,used|(1<<j),k+pop(A[i]^B[j]));
 }tryMap(0,0,0);return best/2;
}
const examples=[1,2].map(t=>{
 const A=Array.from({length:t},()=>[0,3,5,6]).flat(),B=Array.from({length:t},()=>[1,2,4,7]).flat();
 for(let i=0;i<3;i++){
  if(size(A,i)!==size(B,i))throw Error('length mismatch');
  for(let j=i+1;j<3;j++)if(inter(A,i,j)!==inter(B,i,j))throw Error('pair overlap mismatch');
 }
 const delta=B.filter(x=>x===7).length-A.filter(x=>x===7).length, actual=cost(A,B);
 if(actual!==2*Math.abs(delta))throw Error('incorrect edit formula');
 return {inventedDelta:delta,verifiedMinimumSubstitutions:actual};
});
console.log(JSON.stringify({examples,actualTripleCandidateOrObservedOverlapOrReadingVerified:false}));

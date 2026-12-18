'use strict';
const seq=n=>n?seq(n-1).flatMap(x=>[[...x,0],[...x,1]]):[[]];
const hist=x=>[...x].sort().join('');
function retained(A,B,k){
 if(hist(A)!==hist(B))throw Error('not equal class counts');
 const cache=new Map();
 function go(i,mask,t){
  if(i===A.length)return 0;
  const key=[i,mask,...t].join(',');
  if(cache.has(key))return cache.get(key);
  let z=go(i+1,mask,t);
  for(let j=0;j<B.length;j++)if(!(mask&(1<<j))&&B[j]===A[i]){
   for(let d=0;d<k;d++)if(t[d]<j){
    const tt=t.slice();tt[d]=j;tt.sort((a,b)=>a-b);
    z=Math.max(z,1+go(i+1,mask|(1<<j),tt));
   }
  }
  cache.set(key,z);return z;
 }
 return go(0,0,Array(k).fill(-1));
}
function exhaustive(A,B,k){
 let best=0;
 function build(i,mask,p){
  if(i===A.length){
   for(let z=0;z<(1<<p.length);z++){
    const q=p.filter((_,i)=>z&(1<<i));if(q.length<=best)continue;
    const l=q.map(()=>1);
    for(let a=0;a<q.length;a++)for(let b=0;b<a;b++)if(q[b]>q[a])l[a]=Math.max(l[a],l[b]+1);
    if(Math.max(0,...l)<=k)best=q.length;
   }return;
  }
  for(let j=0;j<B.length;j++)if(!(mask&(1<<j))&&A[i]===B[j])build(i+1,mask|(1<<j),[...p,j]);
 }
 build(0,0,[]);return best;
}
let cases=0;
for(let n=1;n<=5;n++)for(const A of seq(n))for(const B of seq(n))if(hist(A)===hist(B)){
 for(const k of [1,2])if(retained(A,B,k)!==exhaustive(A,B,k))throw Error('mismatch');
 cases++;
}
const pairs=[['aabc','acba'],['aabc','baca'],['aaabc','cbaaa']].map(([s,t])=>[...Array.from({length:2},(_,i)=>retained(s.split(''),t.split(''),i+1))]);
if(JSON.stringify(pairs)!=='[[2,3],[2,4],[3,4]]')throw Error('unexpected counterexample');
console.log(JSON.stringify({smallBinaryListPairsChecked:cases,inventedMaxRetainedOneAndTwoStreams:pairs,badCandidateVertexFlowCount:5,exactRealClassOrderOrReadingKnown:false}));

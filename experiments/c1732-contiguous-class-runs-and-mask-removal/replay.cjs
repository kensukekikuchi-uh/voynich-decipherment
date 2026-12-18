'use strict';
const perms=x=>x.length?x.flatMap((z,i)=>perms(x.slice(0,i).concat(x.slice(i+1))).map(y=>[z,...y])):[[]];
function exact(A,B){
 let memo=new Map();
 function f(i,m,t0,t1){
  if(i===A.length)return 0;
  const key=[i,m,t0,t1].join(',');if(memo.has(key))return memo.get(key);
  let q=f(i+1,m,t0,t1);
  for(let j=0;j<B.length;j++)if(!(m&(1<<j))&&A[i]===B[j]){
   if(t0<j)q=Math.max(q,1+f(i+1,m|(1<<j),Math.min(j,t1),Math.max(j,t1)));
   if(t1<j)q=Math.max(q,1+f(i+1,m|(1<<j),t0,j));
  }
  memo.set(key,q);return q;
 }
 return f(0,0,-1,-1);
}
function weighted(A,B,w){
 let states=new Map([['-1,-1',0]]);
 for(const a of A){
  const rank=B.indexOf(a), nxt=new Map(states);
  for(const [key,z] of states){
   const t=key.split(',').map(Number);
   for(let d=0;d<2;d++)if(t[d]<rank){
    const u=t.slice();u[d]=rank;u.sort((x,y)=>x-y);const k=u.join(',');
    nxt.set(k,Math.max(nxt.get(k)||0,z+w[a]));
   }
  }
  states=nxt;
 }
 return Math.max(...states.values());
}
let count=0;
for(const A of perms([0,1,2]))for(const B of perms([0,1,2]))for(let mask=0;mask<8;mask++){
 const w=[0,1,2].map(i=>1+((mask>>i)&1)), expand=s=>s.flatMap(x=>Array(w[x]).fill(x));
 if(exact(expand(A),expand(B))!==weighted(A,B,w))throw Error('wrong weighted reduction');
 count++;
}
const pairs=[['aabbc','abcba'],['abac','acab'],['bac','cab'],['abcb','cbab']];
const vals=pairs.map(([a,b])=>exact(a.split(''),b.split('')));
if(JSON.stringify(vals)!=='[4,4,2,4]')throw Error('wrong toy values');
console.log(JSON.stringify({weightedBlockComparisons:count,firstAppearancesCounterexamples:[{naive:5,exact:vals[0]},{naive:3,exact:vals[3]}],separateBalancedMaskRemoval:{positionsRemovedPerList:1,before:vals[1],after:vals[2]},actualClassOrderOrReadingVerified:false}));

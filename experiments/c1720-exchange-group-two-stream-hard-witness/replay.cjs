'use strict';
const rows = [["V","ZL","main",330,837],["V","ZL","independent",330,515],["V","IT","main",329,815],["V","IT","independent",329,501],["V","RF","main",330,869],["V","RF","independent",330,505],["U","ZL","main",330,976],["U","ZL","independent",330,548],["U","IT","main",330,879],["U","IT","independent",330,509],["U","RF","main",330,885],["U","RF","independent",330,505]];
const F=[1n];for(let i=1;i<=330;i++)F[i]=F[i-1]*BigInt(i);
const cap=(n,s,t)=>F[s+t]*(F[s]**BigInt(Math.floor((n-s-t)/s)))*F[(n-s-t)%s];
function partitions(n,max=n){return n===0?[[]]:Array.from({length:Math.min(n,max)},(_,i)=>i+1).flatMap(k=>partitions(n-k,k).map(x=>[k,...x]));}
let smallChecks=0, checkedBalanceCases=0;
for(let n=2;n<=14;n++){
 const ps=partitions(n);
 for(const p of ps)for(const a of [2,4]){
  const e=p.map(m=>Math.max(0,m-2*a));let x=0,y=0;
  for(const z of e){const lo=Math.floor(z/2),hi=Math.ceil(z/2);if(x<=y){x+=hi;y+=lo;}else{x+=lo;y+=hi;}}
  if(Math.min(x,y)!==Math.floor(e.reduce((u,w)=>u+w,0)/2))throw Error('unbalanced directions');checkedBalanceCases++;
 }
 for(let s=2;s<=Math.min(9,n);s++){
  const by=Array(n-s+1).fill(0n);
  for(const p of ps){const t=p.reduce((a,m)=>a+Math.max(0,m-s),0), P=p.reduce((a,m)=>a*F[m],1n);if(P>by[t])by[t]=P;}
  for(let t=0;t<=n-s;t++){if(by[t]!==cap(n,s,t))throw Error('wrong capacity');smallChecks++;}
 }
}
function lower(n,s,p){
 const target=1n<<BigInt(p);
 for(let t=0;t<=n-s;t++)if(cap(n,s,t)>=target)return t;
 throw Error('unsupported witness exponent');
}
const results=rows.map(([branch,edition,witness,n,p])=>({branch,edition,witness,n,p,linearFixed:lower(n,2,p),referenceCyclicFixedDirection:lower(n,4,p),linearEitherDirection:Math.floor(lower(n,4,p)/2),referenceCyclicEitherDirection:Math.floor(lower(n,8,p)/2)}));
console.log(JSON.stringify({smallCapacityChecks:smallChecks,checkedBalanceCases,results,actualGroupSizesIndependentOrderOrReadingVerified:false}));

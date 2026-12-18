'use strict';
const rows = [["V","ZL","main",330,837],["V","ZL","independent",330,515],["V","IT","main",329,815],["V","IT","independent",329,501],["V","RF","main",330,869],["V","RF","independent",330,505],["U","ZL","main",330,976],["U","ZL","independent",330,548],["U","IT","main",330,879],["U","IT","independent",330,509],["U","RF","main",330,885],["U","RF","independent",330,505]];
const D=[1n];let v=[1n];
for(let n=1;n<=330;n++){
 const w=Array(n+1).fill(0n);let running=0n;
 for(let j=n;j>=1;j--){running+=v[j]||0n;w[j]=running+(v[j-1]||0n);}
 v=w;D[n]=v.reduce((a,b)=>a+b,0n);
}
function perm(x){return x.length?x.flatMap((z,i)=>perm(x.slice(0,i).concat(x.slice(i+1))).map(t=>[z,...t])):[[]];}
function good(x){for(let i=0;i<x.length;i++)for(let j=i+1;j<x.length;j++)for(let k=j+1;k<x.length;k++)if(x[i]>x[j]&&x[j]>x[k])return false;return true;}
for(let n=0;n<=7;n++)if(BigInt(perm(Array.from({length:n},(_,i)=>i)).filter(good).length)!==D[n])throw Error('bad count');
const F=[1n];for(let i=1;i<=330;i++)F[i]=BigInt(i)*F[i-1];const cb=(n,e)=>F[n]/(F[e]*F[n-e]);
const results=rows.map(([branch,edition,witness,n,p])=>{
 const claimed=1n<<BigInt(p);let bestLinear=null,bestRefCircular=null;
 for(let e=0;e<=n;e++){const s=n-e,B=cb(n,e)**2n*F[e]*D[s];
   if(B<claimed)bestLinear=e;
   if(B*BigInt(Math.max(1,2*s))<claimed)bestRefCircular=e;
 }
 return {branch,edition,witness,n,p,bestLinear,bestRefCircular};
});
console.log(JSON.stringify({counts0to7:D.slice(0,8).map(String),checkedPermutationsThrough:7,results,independentlyVerifiedOrderOrReading:false}));

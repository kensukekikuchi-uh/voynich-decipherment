'use strict';
const F=[1n];for(let i=1;i<=14;i++)F[i]=F[i-1]*BigInt(i);
function parts(s,n,max,ban){if(n===0)return s===0?[[]]:[];if(s<n)return [];const out=[];
 for(let j=1;j<=Math.min(max,s-n+1);j++)if(j!==ban)for(const p of parts(s-j,n-1,j,ban))out.push([j,...p]);return out;
}
function hist(base,c){const h={};for(const x of [...base,...Array(6).fill(c),c+1])h[x]=(h[x]||0)+1;return Object.values(h);}
let examined=0,min=null;
for(let c=1;c<=4;c++)for(const p of parts(35-7*c,7,35-7*c,c)){
 examined++;const m=hist(p,c);
 function f(i,r,k){if(i===m.length){if(!r&&(min===null||k<min))min=k;return;}for(let j=0;j<=Math.min(r,m[i]);j++)f(i+1,r-j,k*F[j]*F[m[i]-j]);}
 f(0,5,1n);
}
const group=[6,1,2,3,2], base=[3,3,4,4,4,5,5];
if(String(hist(base,1))!==String(group))throw Error('incompatible profile');
const check=(profiles,bits)=>{
 const n=Array(bits).fill(0);let keys=1n;
 profiles.forEach((x,i)=>{
  if(x.reduce((s,z)=>s+z,0)!==group[i])throw Error('group size');
  x.forEach((z,k)=>{keys*=F[z];for(let b=0;b<bits;b++)if(k&(1<<b))n[b]+=z;});
 });
 if(n.some(x=>x!==5))throw Error('anchor size');
 return String(keys);
};
const two=[[2,2,1,1],[1,0,0,0],[1,0,1,0],[1,1,1,0],[0,1,1,0]];
const three=[[0,1,2,3,4,5],[0],[0,1],[0,2,4],[6,7]].map(w=>Array.from({length:8},(_,k)=>Number(w.includes(k))));
const a=check(two,2),b=check(three,3);
if(min!==48n||a!=='4'||b!=='1')throw Error('wrong capability witness');
console.log(JSON.stringify({examined,oneFiveDistinctAnchorMinimumKeys:String(min),twoSuchAnchorsMinimumKeys:a,minimumNumberNeededForUniqueKeyInSomeCompatibleSyntheticProfile:3,threeAnchorWitnessKeys:b,actualAddedAnchorOrIndependentReadingVerified:false}));

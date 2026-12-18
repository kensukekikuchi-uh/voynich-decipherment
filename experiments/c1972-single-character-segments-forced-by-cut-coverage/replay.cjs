"use strict";
const run = function run(){
 const bits=n=>[0,1,2,3].reduce((a,b)=>a+((n>>b)&1),0),sm=(a,b)=>(a&b)===a;
 const one=c=>{let prev=-1,n=0;for(let j=0;j<5;j++)if(j===4||c&(1<<j)){n+= +(j-prev===1);prev=j;}return n;};const min=(b,t)=>{let z=5;for(let c=0;c<16;c++)if(sm(b,c)&&[0,1,2].every(j=>!(t>>j&1)||(c&(3<<j))))z=Math.min(z,one(c));return z;};
 let singleAndCutOptimumCases=0;for(let b=0;b<16;b++)for(let t=0;t<8;t++){const valid=[];for(let c=0;c<16;c++)if(sm(b,c)&&[0,1,2].every(j=>!(t>>j&1)||(c&(3<<j))))valid.push([bits(c),one(c)]);const g=Math.min(...valid.map(([x])=>x)),u=Math.min(...valid.map(([,y])=>y));if(!valid.some(([x,y])=>x===g&&y===u))throw Error('separate optima');singleAndCutOptimumCases++;}
 const results=new Map();let admissible=0;const cache=Array.from({length:16},(_,b)=>Array.from({length:8},(_,t)=>min(b,t)));
 const avail=[];
 for(let q=0;q<4;q++){const list=[];
 for(let b=0;b<16;b++)if(bits(b)===(q<3?1:0)){
  const required=[0,1,2].reduce((z,j)=>z+((b&(3<<j))?1<<j:0),0);
  for(let hs=1;hs<8;hs++)if(sm(required,hs))
  for(let vs=hs;vs<8;vs++)if(sm(hs,vs))
  for(let hf=0;hf<8;hf++)if(sm(required,hf)&&sm(hf,hs)&&(q<3?hf>0:hf===0))
  for(let vf=1;vf<8;vf++)if(sm(hf,vf)&&sm(vf,vs)&&(q<3?vf===hf:bits(vf)===1)){
   list.push([b,hs,vs,hf,vf]);
  }
 }avail.push(list);}
 const target=[7,8,5,6];
 function walk(i,s,b,t,local){
  if(i===4){
   if(s.some((x,j)=>x!==target[j]))return;
   const u=t.map(a=>4*cache[b][a]),v=[...local,...u],key=v.join(',');
   results.set(key,v);admissible++;return;
  }
  for(const [w,...o] of avail[i]){
   const next=s.map((x,j)=>x+bits(o[j]));if(next.some((x,j)=>x>target[j]))continue;
   walk(i+1,next,w|b,t.map((x,j)=>x|o[j]),local.map((x,j)=>x+cache[w][o[j]]));
  }
 }
 walk(0,[0,0,0,0],0,[0,0,0,0],[0,0,0,0]);
 const unique=j=>[...new Set([...results.values()].map(a=>a[j]))].sort((a,b)=>a-b);
 return {count:admissible,distinctScoreTuples:results.size,local:[0,1,2,3].map(unique),uniform:[4,5,6,7].map(unique),joint:[...results.values()].sort((a,b)=>a.join('').localeCompare(b.join(''))),simultaneousCutAndSingletonOptimumGenericMaskCases:singleAndCutOptimumCases,actualSingletonSegmentsObserved:false};
};
console.log(JSON.stringify(run()));

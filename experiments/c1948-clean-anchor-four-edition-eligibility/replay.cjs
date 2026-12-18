"use strict";
const run = function run(){
 const e=[[1,2],[1,4],[1,8],[2,4],[2,8],[4,8]].map(([a,b])=>a|b), P=[15,23,25,27,29,40],D=[3,4,5,4,7,5],tri=[14,13,11,7];
 const shifts=[0,4,8,12,16,20], enc=a=>a.reduce((z,v,j)=>z+(v<<shifts[j]),0),dec=u=>shifts.map(s=>(u>>>s)&15),positive=(a,b)=>a.every((v,j)=>v<=b[j]);
 function patterns(sub){
  const vertices=[1,2,4,8].filter(a=>a&sub),out=[];
  function f(labels,hi){if(labels.length===vertices.length){if(hi){
     const A=e.map(a=>{if((a&sub)!==a)return 0;const bits=vertices.map((b,i)=>a&b?labels[i]:-1).filter(x=>x>=0);return +(bits[0]!==bits[1]);});out.push(A);}return;}
   for(let w=0;w<=hi+1;w++)f([...labels,w],Math.max(w,hi));}
  f([],-1);return out;
 }
 function combinations(sub){
 const pat=patterns(sub),map=new Map();
 function f(a,j,k,b){if(j===pat.length){map.set(17*enc(a)+b,[a,b,k]);return;}
   const p=pat[j],cost=p.reduce((s,x)=>s+x,0)-1;
   for(let n=0;n+k<=12&&n*cost+b<=16;n++){
    const w=a.map((x,i)=>x+n*p[i]);if(!positive(w,D))break;
    f(w,j+1,k+n,b+n*cost);}
 }
 f([0,0,0,0,0,0],0,0,0);return [...map.values()];
 }
 const triple=tri.map(combinations),four=combinations(15),tcache=new Map(),newA=()=>[0,0,0,0,0,0];
 function getT(t){
  const key=t.join(',');if(tcache.has(key))return tcache.get(key);
  let stage=[[newA(),0,0]];
  const lists=triple.map((list,j)=>list.filter(x=>x[2]<=t[j])).sort((a,b)=>a.length-b.length);
  for(const list of lists){let next=new Map();
   for(const [u,p,k] of stage)for(const [v,q,l] of list){
    if(p+q>16||k+l>12)continue;let sum=u.map((x,j)=>x+v[j]);if(!positive(sum,D))continue;
    const packed=17*enc(sum)+p+q;if(!next.has(packed))next.set(packed,[sum,p+q,k+l]);
   }
   stage=[...next.values()];
  }
  const b=Array.from({length:17},()=>[]);for(const [d,e] of stage)b[e].push(d);
  tcache.set(key,b);return b;
 }
 const rows=[];
 for(let q=0;q<=15;q++){
  const n3=(111-5*q)/2;if(!Number.isInteger(n3)||n3<0||n3+q>48)continue;
  const possible=new Set();let avail=0,valid=0;
  for(let a=0;a<=n3;a++)for(let b=0;b<=n3-a;b++)for(let c=0;c<=n3-a-b;c++){
   const t=[a,b,c,n3-a-b-c],caps=e.map((edge,i)=>P[i]-q-tri.reduce((z,w,j)=>z+((edge&w)===edge?t[j]:0),0));
   if(caps.some(x=>x<0))continue;avail++;
   const tbl=getT(t);let ready=false;
   for(const [f,ef,kf] of four){
    if(kf>q||ready&&possible.has(kf))continue;
    for(const g of tbl[16-ef]){
     let good=true;
     for(let j=0;j<6;j++){const left=D[j]-f[j]-g[j];if(left<0||left>caps[j]){good=false;break;}}
     if(good){ready=true;possible.add(kf);break;}
    }
   }
   if(ready)valid++;
  }
  if(avail)rows.push({allFour:q,three:n3,two:48-q-n3,availabilityConfigurations:avail,disagreementFeasibleConfigurations:valid,fourWithDisagreement:[...possible].sort((a,b)=>a-b),fourWithUnanimity:[...possible].map(z=>q-z).sort((a,b)=>a-b)});
 }
 return {pairOrder:['CF','CH','CV','FH','FV','HV'],eligiblePairCounts:P,disagreeingPairCounts:D,disagreeingSiteCount:12,rows,inkOrPhysicalIdentificationVerified:false};
};
console.log(JSON.stringify(run()));

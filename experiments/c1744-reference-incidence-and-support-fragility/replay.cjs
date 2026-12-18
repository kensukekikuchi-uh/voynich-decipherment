'use strict';
const rows=[["ZL",1,"quire",13,48,29],["ZL",1,"face",0,0,0],["ZL",2,"quire",56,965,249],["ZL",2,"face",12,24,16],["IT",1,"quire",53,442,151],["IT",1,"face",5,7,5],["IT",2,"quire",162,3305,755],["IT",2,"face",39,64,28],["RF",1,"quire",59,604,226],["RF",1,"face",6,11,6],["RF",2,"quire",155,3391,737],["RF",2,"face",35,82,39]];
function ok(n,r,s,m,t){return t>=0&&t<n&&Math.max(t,s)+Math.max(n-t,r-s)<=m&&m<=t*s+(n-t)*r;}
const ts=(n,r,s,m)=>s>0&&s<r?Array.from({length:n},(_,i)=>i).filter(t=>ok(n,r,s,m,t)):s===0?[0]:s===r?[n]:[];
let checks=0;
for(let n=1;n<=3;n++)for(let r=2;r<=4;r++)for(let s=1;s<r;s++){
 const obs=new Map(), banned=(1<<s)-1, all=(1<<r)-1;
 for(let b=1;b<(1<<(n*r));b++){
  const a=Array.from({length:n},(_,i)=>(b>>(i*r))&all);
  if(a.some(x=>!x)||a.reduce((z,x)=>z|x,0)!==all)continue;
  const m=a.reduce((z,x)=>z+x.toString(2).replaceAll('0','').length,0);
  const t=a.filter(x=>!(x&~banned)).length;
  if(!obs.has(m))obs.set(m,new Set());
  obs.get(m).add(t);
 }
 for(let m=0;m<=n*r;m++){
  const seen=[...(obs.get(m)||[])].sort((a,b)=>a-b);
  if(JSON.stringify(seen)!==JSON.stringify(ts(n,r,s,m)))throw Error('incidence mismatch');
  checks++;
 }
}
function limits(a){return a.length?{min:a[0],max:a.at(-1),possibleCount:a.length}:null;}
const out=rows.map(([edition,fold,arm,n,m,r])=>n===0?{edition,fold,arm,unscored:true}:{edition,fold,arm,n,m,r,minSinglySupported:Math.max(0,2*n-m),removeOne:limits(ts(n,r,1,m)),removeTwo:limits(ts(n,r,2,m))});
const itFaceRemoved=[1,2,3,4].map(s=>[s,limits(ts(5,5,s,7))]);
console.log(JSON.stringify({smallEdgeCountCasesChecked:checks,armBounds:out,itFaceRemoved,actualReliedOnComparatorIDOrNewSignOrReadingVerified:false}));

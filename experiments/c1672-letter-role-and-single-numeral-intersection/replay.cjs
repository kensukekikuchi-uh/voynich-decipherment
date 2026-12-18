'use strict';
const panels=[29,24,10], keep=[25,18,5], drop=panels.map((n,i)=>n-keep[i]);
const sequence=(n,a=0)=>Array.from({length:n},(_,i)=>i+a);
const starts=sequence(8).map(x=>[x>>2,(x>>1)&1,x&1]);
const digits=(rank,b)=>{let n=rank, ds=[];do{ds.push(n%b);n=Math.floor(n/b);}while(n);return ds;};
const hasInside=(rank,b,d)=>digits(rank,b).slice(1).includes(d);
const W=(rank,b)=>digits(rank,b).length;
const basic=(b,d,s)=>panels.every((n,i)=>sequence(n,s[i]).filter(r=>hasInside(r,b,d)).length<=drop[i]);
const prove=(b,d,s)=>{
 const eligible=panels.map((n,i)=>sequence(n,s[i]).filter(r=>!hasInside(r,b,d)));
 const clean=eligible.map(k=>k.filter(r=>r%b!==d));
 const count=Math.max(1,keep[0]-clean[0].length);
 const y=eligible[0].filter(r=>r%b===d).slice(0,count);
 if(count>2||y.length!==count||y.some(r=>W(r,b)>2))return false;
 const targets=clean.map((rs,i)=>rs.slice(0,keep[i]-(i===0?count:0)));
 if(targets.some((rs,i)=>rs.length!==keep[i]-(i===0?count:0)))return false;
 const five=new Set(targets[0].slice(0,8));
 if(five.size!==8)return false;
 const used=new Map(y.map(r=>[r,new Set([W(r,b)])]));
 let fiveActual=0;
 for(let i=0;i<3;i++)for(const r of targets[i]){
   if(!used.has(r))used.set(r,new Set());
   const ws=used.get(r);
   const width=i===0&&five.has(r)?5:sequence(5-W(r,b),W(r,b)).find(q=>!ws.has(q));
   if(width===undefined||ws.has(width))return false;
   ws.add(width);if(width===5)fiveActual++;
 }
 return fiveActual===8&&[...used.values()].reduce((n,ws)=>n+ws.size,0)===48;
};
const bases=sequence(25,2).map(b=>{
 const yd=sequence(b-1,1).map(d=>{
  const c=starts.filter(s=>basic(b,d,s)), p=c.filter(s=>prove(b,d,s));
  if(c.length!==p.length)throw Error('admitted construction missing '+b+','+d);
  return [d,p.length];}).filter(x=>x[1]);
 const x6=b!==6?undefined:[0,1].map(s=>sequence(6).filter(d=>sequence(29,s).filter(r=>r%b===d).length<=4&&
  (d===0||sequence(30).some(r=>hasInside(r,b,d)))));
 return {base:b,yDigitStartCounts:yd,...(x6?{oldStandingObservedXDigitsByR1Start:x6}:{})};
});
const minForbidden=sequence(4,2).map(b=>Math.min(...[0,1].flatMap(s=>sequence(b-1,1).map(d=>sequence(29,s).filter(r=>hasInside(r,b,d)).length))));
const r1=sequence(29,1), cr=(a,d)=>a.filter(r=>r%6===d).length;
const both=[0,1].map(s=>{const r2=sequence(24,s);return cr(r1,5)+Math.max(0,cr(r2,5)-(drop[1]-cr(r2,0)));});
if(both.some(x=>x<=6))throw Error('joint obstruction failed');
console.log(JSON.stringify({vSingleAtLeast:keep,maxOmissions:drop,minR1NonfinalPositiveDigitByBase2Through5:minForbidden,branches:bases,yPositiveDigitStartBranches:bases.reduce((n,x)=>n+x.yDigitStartCounts.reduce((a,b)=>a+b[1],0),0),b6XNonMultiples:sequence(30).filter(r=>r%6).length,b6XWordTypesAtLeast:48-sequence(30).filter(r=>r%6).length,b6BothMinimumYTypesByR2Start:both,poolUpperYTypes:6,actualRoleSingleWordIntersectionObserved:false}));

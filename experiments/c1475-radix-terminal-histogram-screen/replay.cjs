'use strict';
const total=29,observed=26,cap=19;
const bs=Array.from({length:17},(_,i)=>i+6);
function compatible(profile,b){
 const q=Math.floor(total/b),r=total%b;
 return profile.length<=b&&profile.every((k,j)=>k<=q+ +(j<r));
}
let hist=0,pass=0;const byBase=Object.fromEntries(bs.map(b=>[b,0]));const spans={},group=new Map();let example;
function rec(s,v,lo){
 if(s===0){
  hist++;
  const p=v.slice().reverse(), allowed=bs.filter(b=>compatible(p,b));
  let upper=22;for(const [i,h] of p.entries())if(h>=2)upper=Math.min(upper,Math.floor((28-i)/(h-1)));
  if(String(allowed)!==String(bs.filter(b=>b>=Math.max(6,p.length)&&b<=upper)))throw Error("closed interval criterion");
  if(!allowed.length)return;pass++;
  for(const b of allowed)byBase[b]++;
  if(allowed.some((b,i)=>b!==allowed[0]+i))throw Error('noninterval');
  const key=allowed[0]+'..'+allowed.at(-1);spans[key]=(spans[key]||0)+1;
  const c=v.length+' '+v.at(-1),old=group.get(c);
  if(c==='13 3'&&old&&!example&&String(old.allowed)!==String(allowed))example=[old,{profile:p,allowed}];
  if(!old)group.set(c,{profile:p,allowed});
  return;
 }
 if(v.length===cap)return;
 for(let x=lo;x<=Math.min(s,5);x++)rec(s-x,[...v,x],x);
}
rec(observed,[],1);
const out={
 C1475:{sortedProfileCriterion:'positive observed counts fit sorted nominal digit counts entrywise',possibleBasesAreAnIntervalIfAny:true,closedUpperBound:"min(22,min_i floor((29-i)/(h_i-1))) with i 1-based and h_i>=2",casesExhausted:hist,feasibleProfileCount:pass},
 C1476:{maxObservedTerminalCount:[2,3,4,5,6],baseUpperBeforeCapacityClamp:[2,3,4,5,6].map(c=>Math.floor(28/(c-1))),base22OnlyFrequencyHistogram:{one:12,two:7}},
 C1477:{numberAnonymousProfilesFeasibleByBase:byBase,possibleBaseSpansOfAbstractCounts:spans},
 C1478:{sameObservedDistinctAndMaxCanHideDifferentBaseIntervals:example,scope:'anonymous counts only, positions omitted'},
 C1479:{historicalHistogramObserved:false,actualNumericCodeVerified:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

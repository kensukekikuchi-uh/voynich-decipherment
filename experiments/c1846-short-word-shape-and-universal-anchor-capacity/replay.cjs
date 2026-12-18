'use strict';
const F=[1n];for(let i=1;i<=14;i++)F[i]=F[i-1]*BigInt(i);
function parts(s,n,max,ban){if(n===0)return s===0?[[]]:[];if(s<n)return [];const out=[];
 for(let j=1;j<=Math.min(max,s-n+1);j++)if(j!==ban)for(const p of parts(s-j,n-1,j,ban))out.push([j,...p]);return out;
}
function hist(base,c){const h={};for(const x of [...base,...Array(6).fill(c),c+1])h[x]=(h[x]||0)+1;return Object.values(h);}
const all=[];
for(let c=1;c<=4;c++)for(const p of parts(35-7*c,7,35-7*c,c))all.push(hist(p,c));
const shapes=Array.from({length:5},(_,i)=>i+1).flatMap(n=>parts(5,n,5,0));
const shapeResults=shapes.map(shape=>{
 let min=null;
 for(const m of all){
  const w=m.map(z=>[z,0,0,0,0,0]);
  function f(i){if(i===shape.length){const k=w.reduce((a,x)=>x.reduce((z,y)=>z*F[y],a),1n);if(min===null||k<min)min=k;return;}
   for(const x of w)if(x[0]){x[0]--;x[shape[i]]++;f(i+1);x[shape[i]]--;x[0]++;}}
  f(0);
 }
 return {shape,minKeys:String(min)};
});
const weight=n=>n.toString(2).replaceAll('0','').length;
const sum=x=>x.reduce((a,b)=>a+b,0);
const P=Array.from({length:8},(_,i)=>weight(i)).sort((a,b)=>a-b);
const lowerThree=sum(P.slice(0,6))+sum(P);
const fixedSix=[0,1,2,4,8,15],restEight=[0,1,2,4,8,14,13,3];
const counts=x=>[0,1,2,3].map(i=>x.filter(v=>v&(1<<i)).length);
if(lowerThree!==19||String(counts(fixedSix))!=='2,2,2,2'||String(counts(restEight))!=='3,3,3,3'||
 new Set(fixedSix).size!==6||new Set(restEight).size!==8||!all.every(m=>m.includes(6)))throw Error('invalid design');
console.log(JSON.stringify({anonymousCompletedCases:all.length,shapeResults,threeBinaryAnchorsMaxMembership:15,worstProfileThreeBitMembershipRequiredAtLeast:lowerThree,universalHypotheticalFiveDistinctAnchors:4,fixedSixMasks:fixedSix,restEightMasks:restEight,actualAnchorsOrReadingVerified:false}));

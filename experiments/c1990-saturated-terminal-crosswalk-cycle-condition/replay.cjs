"use strict";
function run(){
 const examples=[
 {name:'oneConflict',edges:[[0,1]]},
 {name:'twoCycle',edges:[[0,1],[1,0]]},
 {name:'chain',edges:[[0,1],[1,2]]},
 {name:'threeCycleAndLoop',edges:[[0,1],[1,2],[2,0],[3,3]]},
 {name:'competingTargets',edges:[[0,1],[2,1],[1,0]]}
 ];
 function p(S){
  const from=new Set(S.map(x=>x[0])),to=new Set(S.map(x=>x[1])),U=new Set([...from,...to]);if(from.size!==S.length||to.size!==S.length)return null;
  return {free:U.size,selected:S.length,loss:U.size-S.length,pathComponents: [...U].filter(x=>!to.has(x)).length};
 }
 let checked=0;const all=Array.from({length:9},(_,j)=>[Math.floor(j/3),j%3]);
 for(let m=0;m<1<<9;m++){const s=all.filter((_,ix)=>m>>ix&1),z=p(s);if(z){checked++;if(z.loss!==z.pathComponents)throw Error('path accounting');}}
 return {conditionalCalibratingAnchors:19,independentlyMatchedPhysicalAnchors:0,examples:examples.map(x=>{let valid=[];
  for(let m=1;m<1<<x.edges.length;m++){const s=x.edges.filter((_,i)=>m>>i&1),z=p(s);if(z)valid.push(z);}
  return {name:x.name,nonemptyLossValues:[...new Set(valid.map(x=>x.loss))].sort((a,b)=>a-b),largestReplacementWithoutLoss:Math.max(0,...valid.filter(x=>x.loss===0).map(x=>x.selected))};}),
 partialInjectiveEdgeSetsChecked:checked,actualConflictGraphObserved:false};
}
console.log(JSON.stringify(run()));

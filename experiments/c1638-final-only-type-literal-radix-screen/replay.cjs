'use strict';
// Anonymous rank residue and minimum width arithmetic only.
function bounds(){
 const N=63,bases=Array.from({length:25},(_,i)=>i+2);
 const scopes=[['H_all',55,1],['V_all',52,2],['H_single',48,1],['V_single',48,2]];
 const global=scopes.map(([scope,admittedLower,longUpper])=>{
   const notModeled=N-admittedLower;
   const variableWidth=bases.filter(b=>Math.max(0,Math.floor(N/b)-notModeled-b)<=longUpper);
   const allCodewordsLong=bases.filter(b=>Math.max(0,Math.floor(N/b)-notModeled)<=longUpper);
   return {scope,notModeled,longUpper,smallestBaseVariableWidth:variableWidth[0],smallestBaseAllCodewordsLong:allCodewordsLong[0]};
 });
 const r2=[0,1].flatMap(s=>[0,1].map(d=>{
   const N=24, values=Array.from({length:N},(_,i)=>s+i).filter(x=>x%2===d);
   const short=values.filter(x=>x<4).length;
   return {start:s,unit:d,nominal:values.length,shortUpper:short,requiredLongAll:values.length-5-short,requiredLongPure:values.length-6-short};
 }));
 return {global,r2,standaloneEndpointsActuallyVerified:false};
}
console.log(JSON.stringify(bounds()));

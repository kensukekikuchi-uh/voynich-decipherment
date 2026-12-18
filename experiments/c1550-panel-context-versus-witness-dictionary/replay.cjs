'use strict';
// Two artificial cases for exact scope-sensitive consistency costs.
function calc(records){
 // [panel, local site, witness, type]; distinct sites within panels, each record present once.
 const groups=new Map();
 for(const [p,s,v,w] of records){
   if(!groups.has(w))groups.set(w,new Map());
   const g=groups.get(w);
   if(!g.has(p))g.set(p,{sites:new Map(),W:new Set()});
   const h=g.get(p);h.sites.set(s,(h.sites.get(s)||0)+1);h.W.add(v);
 }
 let globalShared=0,globalSeparate=0,panelShared=0,panelSeparate=0,panelGainFormula=0;
 for(const g of groups.values()){
   let a=g.size,b=0;const W=new Set();
   for(const h of g.values()){
     if([...h.sites.values()].some(n=>n===2))b++;
     for(const w of h.W)W.add(w);
     panelSeparate+=h.W.size;
   }
   globalShared+=1+Number(b>0);globalSeparate+=W.size;panelShared+=a+b;
   panelGainFormula+=a-1+Math.max(0,b-1);
 }
 return {n:records.length,exclusions:[globalShared,globalSeparate,panelShared,panelSeparate].map(x=>records.length-x),
   panelGainFormula,witnessSplitGain:[globalSeparate-globalShared,panelSeparate-panelShared]};
}
function report(){
 const examples=[[[0,0,0,0],[1,0,1,0]],[[0,0,0,0],[0,0,1,0],[1,0,0,0],[1,1,1,0]]];
 const x=examples.map(calc);
 return {order:['globalShared','globalSeparate','panelShared','panelSeparate'],examples:x,
   neitherPanelRanksNorDecipheredValuesObserved:true};
}
console.log(JSON.stringify(report()));

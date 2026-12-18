"use strict";
function run(){
 const swap=([a,b])=>a===b?[[a,b]]:[[a,b],[b,a]],pairs=[[[3,4],[4,6]],[[4,4],[3,6]]],layouts=[];
 for(const [s,t] of pairs)for(const a of swap(s))for(const b of swap(t)){
  const seen=new Map();
  for(const [i,[x,y]] of [a,b].entries()){
   for(const [br,shape] of [['erase',[x,y]],['occupyFirst',[x-1,y]],['occupySecond',[x,y-1]]]){
    const key=shape.join(',');if(seen.has(key))throw Error("ambiguous length");
    seen.set(key,[i,br]);}
  }layouts.push({a,b,distinctTrimmedLengthOptions:seen.size});
 }
 const A=['abc','defg'],raw=['ab!','defg'],trim=raw.map(s=>s.replace('!','')),d=trim.join('.')===A.join('.'),w=raw.map(x=>x.replace('!','c')).join('.')===A.join('.');
 return {layouts,example:{crossTagErasureExact:d,oneSlotWithoutTagCrossingEligible:false,crossTagOneSlotCanFit:w},
 inheritedTwoWordWindowCaps:{H:17,V:16},maximumLengthEligibleLabelConventionCombinationsPerWindow:1,actualCombinedEligibleOrPassingCountObserved:false};
}
console.log(JSON.stringify(run()));

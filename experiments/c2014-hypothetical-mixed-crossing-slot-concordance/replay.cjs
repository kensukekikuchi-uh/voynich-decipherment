"use strict";
function run(){
 const rows=[];
 for(const s of ['abcd','aabc','abac','def']){
  const by=new Map();const D=(s,j)=>s.slice(0,j)+s.slice(j+1);
  for(let j=0;j<s.length;j++){const key=D(s,j);if(!by.has(key))by.set(key,[]);by.get(key).push(j);}
  for(const cls of by.values()){
   const choices=cls.length;
   let same=0,separate=0;
   for(const h of cls)for(const v of cls){
    if(h===v)same++;else separate++;
    const supplied=Array.from({length:s.length},(_,j)=>j!==h||j!==v);if(supplied.filter(x=>!x).length!== +(h===v))throw Error('union');
   }
   rows.push({inventedWordLength:s.length,classesSize:choices,slotPairCounts:[same,separate]});
  }
 }
 return {masksFromOneExamplePerDeletionClass:rows,archivedLargestPossibleRepeatMultiplicityInATwoWordComponent:2,actualPairedMixedHitObserved:false};
}
console.log(JSON.stringify(run()));

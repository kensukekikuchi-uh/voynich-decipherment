'use strict';
const n=29,m=26,keep=n-m,cap=19;
const range=n=>Array.from({length:n},(_,i)=>i);
const triples=[];
for(let a=0;a<n;a++)for(let b=a+1;b<n;b++)for(let c=b+1;c<n;c++)triples.push([a,b,c]);
function census(q,offset){
 const mod=z=>(z+offset)%q, o={},raw=range(n);
 const counts=new Map();for(const i of raw)counts.set(mod(i),(counts.get(mod(i))||0)+1);
 let accepted=0,min=n,max=0;
 for(const t of triples){
  const z=new Set(raw.filter(i=>!t.includes(i)).map(mod)).size;
  min=Math.min(min,z);max=Math.max(max,z);
  if(z<=cap){
   accepted++;
   const singles=t.filter(i=>counts.get(mod(i))===1).length;
   const fullDouble= [...new Set(t.map(mod))].filter(m=>counts.get(m)===2&&t.filter(i=>mod(i)===m).length===2).length;
   const key=singles+' '+fullDouble;o[key]=(o[key]||0)+1;
  }
 }
 return {accepted,min,max,bySinglesAndCompletelyDroppedDoubles:o};
}
const boundary={};
for(const b of [18,19,20,21,22,23,29,30]){
 const base=census(b,0);
 for(let offset=1;offset<b;offset++){
   if(JSON.stringify(census(b,offset))!==JSON.stringify(base))throw Error('offset dependence');
 }
 boundary[b]=base;
}
const out={
 C1471:{nominal:n,observed:m,omitted:keep,olderLastCharacterTypeUpper:cap,possibleBaseAfterCapacityScreen:[Math.ceil(Math.sqrt(n)),cap+keep],compressedObservedRankBaseUpper:cap},
 C1472:{hypotheticalOmissionTriples:triples.length,capacityTables:boundary},
 C1473:{base22ZeroBasedSingletonIndexRange:[7,21],base22EveryOmissionMustBeSingleton:true,base22NecessaryCheck:'none of the omitted offsets lie in the first or last seven of the nominal run'},
 C1474:{actualRankOrderObserved:false,actualTerminalTwoSlotCoverageObserved:false,actualOmissionIndicesObserved:false,verifiedManuscriptReadings:0}
};
for(const [k,z] of Object.entries(out))console.log(JSON.stringify({[k]:z}));

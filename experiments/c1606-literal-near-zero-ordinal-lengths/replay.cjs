'use strict';
// Length-band arithmetic from fixed anonymous margins. No source access.
function shape(){
 const L=[29,24,10], kept=[26,19,7], multi=[1,1,2], need=8;
 const orders=['123','132','213','231','312','321'], sum=z=>z.reduce((a,b)=>a+b,0);
 function range(start,j) {
  const band=Math.max(0,Math.min(start+L[j]-1,31)-Math.max(start,16)+1);
  return {start,band,pureLower:Math.max(0,band-(L[j]-kept[j])-multi[j]),pureUpper:Math.min(band,kept[j])};
 }
 const local=[0,1].map(s=>{const r=L.map((_,j)=>range(s,j));return {start:s,panels:r,
  pooledPureBounds:[sum(r.map(x=>x.pureLower)),sum(r.map(x=>x.pureUpper))],
  r1ExceedsHistoricalTotal:r[0].pureLower>need};});
 const continuous=orders.flatMap(order=>[0,1].map(start=>{
  let s=start;const r=Array(3);
  for(const q of order){const j=Number(q)-1;r[j]=range(s,j);s+=L[j];}
  const z=[sum(r.map(x=>x.pureLower)),sum(r.map(x=>x.pureUpper))];
  return {order,start,panels:r,pooledPureBounds:z,compatibleWithEightInWidthProjection:z[0]<=need&&need<=z[1]};
 }));
 return {local,continuous,nonbinaryFirstPossibleLengthFiveRank:81,largestScopedGlobalRank:63,actualOrdinalSystemVerified:false};
}
console.log(JSON.stringify(shape()));

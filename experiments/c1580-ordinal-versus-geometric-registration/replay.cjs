'use strict';
// Four-candidate anonymous artificial layout. No manuscript input.
function phi(){
 const baseU=[0,200,400,600,800,1000].map((x,k)=>({id:'u'+k,x}));
 const baseD=[0,80,205,229,250].map((x,k)=>({id:'d'+k,x}));
 const toRef=(arr,sort)=>{const out=arr.map(({id,x})=>({id,x:1000-x}));return sort?out.sort((a,b)=>a.x-b.x):out;};
 const nearest=(u,q,coord)=>{
   const rows=u.map((v,k)=>({id:v.id,distance:Math.abs(coord(u,v.x)-coord(q.line,q.x)),k}))
     .filter(x=>x.k>0&&x.k<u.length-1).sort((a,b)=>a.distance-b.distance);
   if(rows[0].distance===rows[1].distance) return null;
   return {id:rows[0].id,margin:Number((rows[1].distance-rows[0].distance).toFixed(12))};
 };
 const predict=(u,d)=>{
   const i=d.findIndex(x=>x.id==='d2'),delta=u.length-d.length;
   const q={line:d,x:d[i].x};
   const norm=(r,x)=>{const X=r.map(v=>v.x),a=Math.min(...X),b=Math.max(...X);return (x-a)/(b-a);};
   return {fromSequenceStart:u[i].id,fromSequenceEnd:u[i+delta].id,
     absolute:nearest(u,q,(_,x)=>x),relativeSpan:nearest(u,q,norm)};
 };
 const cases=[predict(baseU,baseD),predict(toRef(baseU,true),toRef(baseD,true)),predict(toRef(baseU,false),toRef(baseD,false)),predict(baseU,baseD.map(x=>({...x,x:x.x+450})))];
 return {syntheticOnly:true,minLengths:[6,5],cases:cases.map((r,i)=>({case:['original','reflectReindexPhysical','reflectKeepSequence','translateLowerOnly'][i],...r})),actualCoordinatesOrWordIdentityObserved:false};
}
console.log(JSON.stringify(phi()));

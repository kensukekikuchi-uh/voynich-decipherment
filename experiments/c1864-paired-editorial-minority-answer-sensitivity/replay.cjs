"use strict";
function run(){
const data=[{n:[89,182,196],h:[184,224,289],margin:123},{n:[104,185,197],h:[191,235,282],margin:129}];
const cap=(n,a,b)=>[Math.max(0,a+b-n),Math.min(a,b)], split=(s,a,b)=>[Math.max(0,s-b),Math.min(a,s)];
const bound=(a,threshold)=>Math.max(Math.ceil(threshold/2),threshold-a);
const arr=data.map(({n:[z,i,r],h:[p,q,s],margin})=>{
 const pts=Array.from({length:z+1},()=>[Infinity,-Infinity]), 
 dx=split(p,z,i),dy=split(q,z,r),dt=split(s,i,r);
 let minMinorityReversalSlack=Infinity;
 for(let x=dx[0];x<=dx[1];x++)for(let y=dy[0];y<=dy[1];y++)for(let t=dt[0];t<=dt[1];t++){
 const [alo,ahi]=cap(z,x,y),[blo,bhi]=cap(i,p-x,t),[clo,chi]=cap(r,q-y,s-t),lo=blo+clo-r,hi=bhi+chi-r;
 for(let a=alo;a<=ahi;a++){pts[a][0]=Math.min(pts[a][0],lo);pts[a][1]=Math.max(pts[a][1],hi);}
 // Minimum lost net if all non-monotonic selective positives test the "both".
 minMinorityReversalSlack=Math.min(minMinorityReversalSlack,x+y-ahi+r-chi);
 }
 return {pts,margin,minMinorityReversalSlack,atLeastOneZMajorityCall:q-r};
});
function result(arc){
  let out={eligibleZBothMajority:[Infinity,-Infinity],callNonAdvantage:[Infinity,-Infinity],callReversal:[Infinity,-Infinity],doubleNonAdvantage:[Infinity,-Infinity],doubleReversal:[Infinity,-Infinity]},D=[Infinity,-Infinity];
  const span=(ar,x,y=x)=>{ar[0]=Math.min(ar[0],x);ar[1]=Math.max(ar[1],y)};
  for(let a=0;a<arc.pts.length;a++){const [dlo,dhi]=arc.pts[a];if(!Number.isFinite(dlo))continue;
    span(out.eligibleZBothMajority,a);span(D,a+dlo,a+dhi);
    span(out.callNonAdvantage,bound(a,Math.ceil(arc.margin/2)));
    span(out.callReversal,bound(a,Math.floor(arc.margin/2)+1));
    span(out.doubleNonAdvantage,bound(a,a+dlo),bound(a,a+dhi));
    span(out.doubleReversal,bound(a,a+dlo+1),bound(a,a+dhi+1));
  }
  return {...out,doubleOriginalMargins:D,minDoubleMinorityPositiveSlack:arc.minMinorityReversalSlack};
}
const [A,B]=arr,pool=Array.from({length:A.pts.length+B.pts.length-1},()=>[Infinity,-Infinity]);
for(let x=0;x<A.pts.length;x++)for(let y=0;y<B.pts.length;y++){
 const [al,ah]=A.pts[x],[bl,bh]=B.pts[y];if(Number.isFinite(al)&&Number.isFinite(bl)){
 pool[x+y][0]=Math.min(pool[x+y][0],al+bl);pool[x+y][1]=Math.max(pool[x+y][1],ah+bh);
 }
}
return {folds:arr.map(result),pooled:result({pts:pool,margin:A.margin+B.margin,minMinorityReversalSlack:A.minMinorityReversalSlack+B.minMinorityReversalSlack}),minimumZMajorityCallsByFold:arr.map(d=>d.atLeastOneZMajorityCall),observationalTruth:null};
}
console.log(JSON.stringify(run()));

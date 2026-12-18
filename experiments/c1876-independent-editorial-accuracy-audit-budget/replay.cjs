"use strict";
const run = function(){
const rows=[{n:[89,182,196],h:[184,224,289],d:123},{n:[104,185,197],h:[191,235,282],d:129}], C=(n,x,y)=>[Math.max(0,x+y-n),Math.min(x,y)], S=(s,a,b)=>[Math.max(0,s-b),Math.min(s,a)], th=(A,t)=>Math.max(0,Math.ceil(t/2),t-A);
function front({n:[z,i,r],h:[p,q,s],d}){
 const N=Array.from({length:z+1},()=>[Infinity,-Infinity]), dx=S(p,z,i),dy=S(q,z,r),dt=S(s,i,r);
 for(let x=dx[0];x<=dx[1];x++)for(let y=dy[0];y<=dy[1];y++)for(let t=dt[0];t<=dt[1];t++){
   const [alo,ahi]=C(z,x,y),[blo,bhi]=C(i,p-x,t),lo=i+2*r-p-q-s+x+y+blo,hi=lo+bhi-blo;
   for(let a=alo;a<=ahi;a++){N[a][0]=Math.min(N[a][0],lo);N[a][1]=Math.max(N[a][1],hi);}
 }return {N,d};
}
const [A,B]=rows.map(front),N=Array.from({length:A.N.length+B.N.length-1},()=>[Infinity,-Infinity]);
for(let a=0;a<A.N.length;a++)for(let b=0;b<B.N.length;b++){const x=A.N[a],y=B.N[b];if(!isFinite(x[0])||!isFinite(y[0]))continue;let t=N[a+b];t[0]=Math.min(t[0],x[0]+y[0]);t[1]=Math.max(t[1],x[1]+y[1]);}
function report({N,d}){let bounds=[Infinity,-Infinity],neg=[Infinity,-Infinity],w=[null,null];N.forEach(([l,h],a)=>{if(!isFinite(l))return;let u=th(a,d+l-Math.floor((d-1)/2)),v=th(a,d+h-Math.floor((d-1)/2));if(u<bounds[0]){bounds[0]=u;w[0]=[a,l]}if(v>bounds[1]){bounds[1]=v;w[1]=[a,h]}neg[0]=Math.min(neg[0],l);neg[1]=Math.max(neg[1],h);});return {bounds,neg,w};}
return {perFold:[A,B].map(report),pooled:report({N,d:A.d+B.d}),knownTruth:false};
};
console.log(JSON.stringify(run()));

"use strict";
function run(){
const data=[{n:[89,182,196],h:[184,224,289],margin:123},{n:[104,185,197],h:[191,235,282],margin:129}],
 C=(n,a,b)=>[Math.max(0,a+b-n),Math.min(a,b)],S=(s,a,b)=>[Math.max(0,s-b),Math.min(s,a)],choose=(a,t)=>Math.max(Math.ceil(t/2),t-a);
function blank(n){return Array.from({length:n+1},()=>({callPossible:false,callImpossible:false,doubleAll:[Infinity,-Infinity],doublePossible:[Infinity,-Infinity],doubleImpossible:[Infinity,-Infinity]}));}
const upd=(o,lo,hi)=>{o[0]=Math.min(o[0],lo);o[1]=Math.max(o[1],hi);};
function get({n:[z,i,r],h:[p,q,s],margin}){
 let out=blank(z),choices=0,dx=S(p,z,i),dy=S(q,z,r),dt=S(s,i,r);
 for(let x=dx[0];x<=dx[1];x++)for(let y=dy[0];y<=dy[1];y++)for(let t=dt[0];t<=dt[1];t++){
   choices++;
   const [alo,ahi]=C(z,x,y),[blo,bhi]=C(i,p-x,t),[clo,chi]=C(r,q-y,s-t),
   ilo=i+2*r-p-q-s+x+y+blo,ihi=ilo+bhi-blo;
   for(let a=alo;a<=ahi;a++){const o=out[a];
     o.callPossible ||= ihi>0;o.callImpossible ||= ilo===0;
     upd(o.doubleAll,a+blo+clo-r,a+bhi+chi-r);
     if(clo<r)upd(o.doublePossible,a+blo+clo-r,a+bhi+Math.min(chi,r-1)-r);
     if(chi===r)upd(o.doubleImpossible,a+blo,a+bhi);
   }
 }
 return {out,margin,choices};
}
const B=data.map(get), P=blank(193);
for(let a=0;a<B[0].out.length;a++)for(let b=0;b<B[1].out.length;b++){
 const x=B[0].out[a],y=B[1].out[b],p=P[a+b];if(!isFinite(x.doubleAll[0])||!isFinite(y.doubleAll[0]))continue;
 upd(p.doubleAll,x.doubleAll[0]+y.doubleAll[0],x.doubleAll[1]+y.doubleAll[1]);
 p.callPossible ||= x.callPossible||y.callPossible;p.callImpossible ||= x.callImpossible&&y.callImpossible;
 if(isFinite(x.doublePossible[0]))upd(p.doublePossible,x.doublePossible[0]+y.doubleAll[0],x.doublePossible[1]+y.doubleAll[1]);
 if(isFinite(y.doublePossible[0]))upd(p.doublePossible,x.doubleAll[0]+y.doublePossible[0],x.doubleAll[1]+y.doublePossible[1]);
 if(isFinite(x.doubleImpossible[0])&&isFinite(y.doubleImpossible[0]))
 upd(p.doubleImpossible,x.doubleImpossible[0]+y.doubleImpossible[0],x.doubleImpossible[1]+y.doubleImpossible[1]);
}
function summarize({out,margin}){
 let callNonAdvantage=[Infinity,-Infinity],callReverseWhenPossible=[Infinity,-Infinity],callReverseCanFail=false,
 doubleNonAdvantage=[Infinity,-Infinity],doubleReverseWhenPossible=[Infinity,-Infinity],doubleNonAdvantageWhereReverseFails=[Infinity,-Infinity];
 for(let a=0;a<out.length;a++) {const o=out[a];if(!isFinite(o.doubleAll[0]))continue;
 upd(callNonAdvantage,choose(a,margin),choose(a,margin));
 if(o.callPossible)upd(callReverseWhenPossible,choose(a,margin+1),choose(a,margin+1));
 callReverseCanFail ||= o.callImpossible;
 upd(doubleNonAdvantage,...o.doubleAll);
 if(isFinite(o.doublePossible[0]))upd(doubleReverseWhenPossible,...o.doublePossible.map(v=>v+1));
 if(isFinite(o.doubleImpossible[0]))upd(doubleNonAdvantageWhereReverseFails,...o.doubleImpossible);
 }
 return {callNonAdvantage,callReverseWhenPossible,callReverseCanFail,doubleNonAdvantage,doubleReverseWhenPossible,doubleNonAdvantageWhereReverseFails};
}
return {byFold:B.map(summarize),pooled:summarize({out:P,margin:B[0].margin+B[1].margin}),individualVerifiedAnswerCount:0};
}
console.log(JSON.stringify(run()));

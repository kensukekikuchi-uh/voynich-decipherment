"use strict";
const run = function run(){
 const A='aabb',Hrun=[0,1],Vrun=[2,3],take=(s,i)=>s.slice(0,i)+s.slice(i+1),target=new Set([take(A,0),take(A,2)]),
 fits=s=>Array.from({length:s.length},(_,i)=>take(s,i)).some(x=>target.has(x));
 let single=0,doubleFail=0;
 function go(i,s,d){if(d>2)return;if(i===4){if(d===1&&!fits(s))single++;if(d===2&&!fits(s))doubleFail++;return;}
 for(const ch of ['a','b','x'])go(i+1,s+ch,d+ +(ch!==A[i]));}
 go(0,'',0);
 if(single!==0||doubleFail===0)throw Error('necessary bound');
 const B='aabbc',C='aabbx',D=new Set([take(B,0),take(B,2)]);
 if(Array.from({length:C.length},(_,i)=>take(C,i)).some(x=>D.has(x)))throw Error('outside condition');
 return {shortAbstractWord:{runUnion:[...Hrun,...Vrun],examinedAlphabetSize:3,oneReplacementRejectedByBoth:single,twoReplacementRejectedByBoth:doubleFail},outsideRunOneReplacementCanBeRejectedByBoth:true,actualCAndFEditDistanceObserved:false};
};
console.log(JSON.stringify(run()));

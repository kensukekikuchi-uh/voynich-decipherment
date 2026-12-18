'use strict';
const source={r:[2,1,0],a:[1,1,0],b:[1,0,1],c:[0,1,1],zero:[0,0,0]};
const target={R:[2,1,0],x:[1,1,1],y:[1,0,0],z:[0,1,0],w:[0,0,1]};
const perm=x=>x.length?x.flatMap((v,i)=>perm(x.slice(0,i).concat(x.slice(i+1))).map(y=>[v,...y])):[[]];
function signature(A,idx){return Object.values(A).map(v=>idx.map(i=>v[i])).filter(v=>v.some(x=>x)).map(v=>v.join(',')).sort().join(';');}
const pairOK=[[0,1],[0,2],[1,2]].map(p=>signature(source,p)===signature(target,p));
const s=Object.values(source),t=Object.values(target);
function cost(m,idx=[0,1,2]){return s.reduce((z,v,i)=>z+idx.reduce((n,j)=>n+Math.abs(v[j]-t[m[i]][j]),0),0)/2;}
const maps=perm([0,1,2,3,4]), opt=Math.min(...maps.map(m=>cost(m)));
const wrong=Math.min(...maps.filter(m=>m[0]!==0).map(m=>cost(m)));
const D=Object.values(target).slice(1).filter(x=>x.every(Boolean)).length-Object.values(source).slice(1).filter(x=>x.every(Boolean)).length;
if(pairOK.some(x=>!x)||D!==1||opt!==2||wrong!==3)throw Error('synthetic anchor failure');
console.log(JSON.stringify({pairOK,inventedReducedDelta:D,minBagReplacement:opt,minIfBreakRepeatMapping:wrong,actualTripleDoubledTypeOrReadingVerified:false}));

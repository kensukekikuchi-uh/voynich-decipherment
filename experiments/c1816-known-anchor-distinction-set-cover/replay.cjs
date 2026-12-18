'use strict';
const a=[[1,1,2,2],[1,2,1,2],[2,1,1,1]], labels=['A','B','D'];
function forced(ids){const signature=a[0].map((_,i)=>ids.map(j=>a[j][i]));
 return signature.flatMap((v,i)=>v.some(x=>x!==0)&&signature.filter(w=>w.join(',')===v.join(',')).length===1?[i]:[]);}
const target=[0,1,2,3], demands=[];
for(const t of target){demands.push([t]);for(const c of target)if(c!==t)demands.push([t,c]);}
const ok=ids=>demands.every(([p,q])=>ids.some(i=>q===undefined?a[i][p]!==0:a[i][p]!==a[i][q]));
const subsets=Array.from({length:8},(_,b)=>[0,1,2].filter(j=>b&(1<<j)));
if(subsets.some(x=>ok(x)!==(forced(x).length===4)))throw Error('cover inconsistent');
const opt=subsets.filter(ok).sort((x,y)=>x.length-y.length)[0];
const first=[0,1,2].sort((i,j)=>forced([j]).length-forced([i]).length)[0];
const seconds=[0,1,2].filter(i=>i!==first).map(i=>({added:labels[i],forced:forced([first,i]).length}));
if(first!==2||seconds.some(x=>x.forced!==2)||opt.length!==2)throw Error('weak counterexample');
function grid(p,q){const type=Array.from({length:p*q},(_,x)=>x);
 const f=ids=>{const x=type.map(t=>ids.map(k=>k===0?Math.floor(t/q)+1:k===1?t%q+1:t===0?2:1).join(','));return x.filter(xi=>x.filter(y=>y===xi).length===1).length;};
 const row={p,q,initial:[f([0]),f([1]),f([2])],greedyAfterTwo:[f([2,0]),f([2,1])],optimalAfterTwo:f([0,1])};
 if(String(row.initial)!=='0,0,1'||String(row.greedyAfterTwo)!=='1,1'||row.optimalAfterTwo!==p*q)throw Error('grid condition');return row;}
console.log(JSON.stringify({grids:[grid(3,3),grid(5,5)],sizesBySubsets:subsets.map(x=>[x.map(i=>labels[i]),forced(x).length]),knownDemandMinimum:opt.map(i=>labels[i]),greedyFirst:labels[first],greedySeconds:seconds,actualOptimalAnchorSetOrReadingVerified:false}));

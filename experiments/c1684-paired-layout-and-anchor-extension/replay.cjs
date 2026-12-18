'use strict';
const A=[10,25,65,75,80,85,115], B=A.map(x=>x-10), lower=[5,20,75,95,110];
const nearest=(xs,v)=>xs.map((x,i)=>[i+1,Math.abs(x-v)]).sort((a,b)=>a[1]-b[1]);
const d=3, a=2, ord=[d,A.length-lower.length+d], g=[A,B].map(X=>nearest(X,lower[d-1])[0][0]);
const anc=[A,B].map(X=>nearest(X,lower[a-1])[0]);
const gaps=[A,B].flatMap(X=>[a,d].map(i=>{const r=nearest(X,lower[i-1]);return r[1][1]-r[0][1];}));
const allIds=[a,...ord,...g];
if(new Set(allIds).size!==5||allIds.some(i=>i<=1||i>=A.length)||anc.some(([i,dist])=>i!==a||dist!==5))throw Error('unregistered fixture');
const perms=x=>x.length===0?[[]]:x.flatMap((e,i)=>perms(x.slice(0,i).concat(x.slice(i+1))).map(y=>[e,...y]));
const patterns=(lock, common, dirs=ord)=>{
 const maps=perms(allIds).map(p=>new Map(allIds.map((x,i)=>[x,p[i]]))).filter(m=>lock.every(x=>m.get(x)===x));
 const P=new Set(), R=new Set();
 for(const F of maps)for(const G of common?[F]:maps){P.add(JSON.stringify([F.get(g[0]),G.get(g[1])]));
   for(const x of dirs)R.add(JSON.stringify([F.get(x),G.get(x)]));}
 const mask=S=>[...new Set([...S].map(x=>{const [a,b]=JSON.parse(x);return a===b?'equal':'different';}))].sort();
 return {geometricEqualityPatterns:mask(P),ordinalEqualityPatterns:mask(R),namedPairOverlap:[...P].filter(x=>R.has(x)).length};
};
console.log(JSON.stringify({minimum:[7,5],ord,g,anc,gaps,sharedMap:patterns([a],true),refitExternalAnchorOnly:patterns([a],false),refitOneGeometricAnchor:patterns([a,g[0]],false),refitBothOrdinalPlusOneGeometric:patterns([a,...ord,g[0]],false),refitFixedOrdinalPlusOneGeometric:patterns([a,ord[0],g[0]],false,[ord[0]]),actualPairedOutcomesObserved:false}));

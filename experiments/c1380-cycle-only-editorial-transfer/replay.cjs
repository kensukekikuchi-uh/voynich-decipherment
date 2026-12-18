'use strict';
function maps(es){
 const mode=(rows)=>{
  const a=new Map();for(const [x,y] of rows)a.set(x,(a.get(x)||[]).concat(y));
  return x=>a.get(x)?.length===1?a.get(x)[0]:x;
 };
 const f=mode(es), g=mode(es.map(([x,y])=>[y,x]));
 return {f,g,reciprocal:es.filter(([x,y])=>f(x)===y&&g(y)===x)};
}
function cycles(es){
 const a=new Map(es);
 return es.filter(([x,y])=>{
  let z=y;for(let j=0;j<es.length;j++){
   if(z===x)return true;if(!a.has(z))return false; z=a.get(z);
  }
  return false;
 });
}
function verifySmall(){
 let n=0;const q=[0,1,2,3];
 function t(i,es,used){
  if(i<q.length){
   t(i+1,es,used);
   for(const y of q)if(y!==i&&!used.has(y))t(i+1,[...es,[i,y]],new Set([...used,y]));
   return;
  }
  const safe=cycles(es),{f,g}=maps(es),D=new Set(es.map(x=>x[0])),R=new Set(es.map(x=>x[1]));
  if(q.some(x=>(g(f(x))!==x)!==(R.has(x)&&!D.has(x))||(f(g(x))!==x)!==(D.has(x)&&!R.has(x))))throw Error('copy fill theorem');
  const s=maps(safe);
  if(!q.every(x=>s.g(s.f(x))===x&&s.f(s.g(x))===x))throw Error('all cycles must pass');
  for(let m=0;m<2**es.length;m++){
   const test=es.filter((_,j)=>m>>j&1),{f,g}=maps(test);
   const inv=q.every(x=>g(f(x))===x&&f(g(x))===x);
   if(inv!== (cycles(test).length===test.length)|| (inv&&!test.every(e=>safe.includes(e))))throw Error('maximal cycle theorem');
  }
  n++;
 }
 t(0,[],new Set());return n;
}
const edges=[[0,1],[1,0],[2,3],[4,5],[6,5],[6,7],[8,9]];
const base=maps(edges),safe=cycles(base.reciprocal), gated=maps(safe);
const lens=[...Array(13).fill(7),...Array(26).fill(6),...Array(9).fill(7),...Array(3).fill(6)];
function check(r,b){
 const differences=[...Array(r).fill([0,1]),...Array(6-r).fill([2,3]),...Array(4).fill([4,5]),...Array(2).fill([4,12]),...Array(5).fill([13,12])];
 const slots=[];let d=0,j=0;
 for(const [w,n] of lens.entries())for(let k=0;k<n;k++){
   let x=14,y=14;
   if(w>=39&&(k===1||(w<44&&k===2)))[x,y]=differences[d++];
   else if(k>0&&k<n-1){
     if(j<b)x=y=0;else if(j<138)x=y=4;else if(j<197-b)x=y=7; j++;
   }
   slots.push([x,y,k>0&&k<n-1]);
 }
 const score=({f,g})=>{
  let h=[0,0,0],v=[0,0,0];
  for(const [x,y,intr] of slots){
   const fx=intr?f(x):x,gy=intr?g(y):y;
   if(x===y){h[1]+=fx!==y;v[1]+=gy!==x;}else {h[0]+=fx===y;v[0]+=gy===x;}
   h[2]+=fx!==y;v[2]+=gy!==x;
  }
  return [h,v];
 };
 const newScore=score(gated),want=[r,b,17-r+b];
 if(d!==17||j<197||JSON.stringify(score(base))!=='[[10,138,145],[6,59,70]]'||JSON.stringify(newScore)!==JSON.stringify([want,want]))throw Error('inconsistent fixture');
 return newScore;
}
let c=0;for(let r=0;r<=6;r++)for(let b=0;b<=59;b++){check(r,b);c++;}
const out={
 C1380:{forwardThenReverseFailure:'range-minus-domain',reverseThenForwardFailure:'domain-minus-range',scope:'same finite role alphabet, identity on nonselected symbols'},
 C1381:{uniqueLargestGloballyReversibleSubset:'all cycle edges',smallPartialInjectionsChecked:verifySmall(),retainedInExample:safe.length},
 C1382:{correctedOldDiscrepanciesEach:[0,6],newDamageToInitiallyEqualEach:[0,59],bothDirectionsHaveIdenticalCharacterError:true,commonCharacterErrorRange:[11,76]},
 C1383:{syntheticPairs:c,bestBoth:check(6,0),worstBoth:check(0,59),copyBaseline:17,strictWin:'b < r',tie:'b = r'},
 C1384:{actualCycleMembership:null,actualCorrectedAndDamage:null,pairedExactWordStatusIdenticalOnFixedRoles:true,actualExactWordCount:null,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

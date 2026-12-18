'use strict';
const profiles=new Set();const trials=[];
for(const d of [[1,1,1,1,3],[1,1,1,2,2]]){
 let cases=0;const sets=new Set();
 function f(i,w){
  if(i===d.length){
   if(w.every(Boolean)){cases++;const s=w.slice().sort((a,b)=>b-a).join(',');sets.add(s);profiles.add(s);}
   return;
  }
  for(let b=1;b<32;b++)if(b.toString(2).replaceAll('0','').length===d[i])f(i+1,w.map((x,j)=>x+((b&(1<<j))?6/d[i]:0)));
 }
 f(0,[0,0,0,0,0]);trials.push({markedDegrees:d,labeledOrdinaryGraphsWithThisFixedDegreeOrder:cases,profiles:sets.size});
}
const cmp=(a,b)=>{for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]-b[i];return 0;};
const vectors=[...profiles].map(s=>s.split(',').map(Number)).sort(cmp);
const H=a=>a.reduce((n,z)=>n+z*z,0);
const groups=[];
function g(n,r,m,out,last){
 if(n===0&&r===0&&m===0){groups.push(out);return;}
 for(let a=1;a<=n;a++)for(let b=1;b<=r;b++){const k=10*a+b;if(k>=last&&a*b<=m)g(n-a,r-b,m-a*b,[...out,[a,b]],k);}
}
g(5,5,7,[],0);
const conditional=groups.map(p=>p.flatMap(([a,b])=>Array(b).fill(6*a/b)).sort((a,b)=>b-a)).sort(cmp);
const range=f=>[Math.min(...vectors.map(f)),Math.max(...vectors.map(f))];
if(vectors.length!==12||conditional.length!==4||range(H).join(',')!=='180,372')throw Error('unexpected margin');
console.log(JSON.stringify({trials,weightUnit:[1,30],attainableVectors:vectors,largestWeightUnits:range(x=>x[0]),squaredWeightNumeratorsOver900:range(H),conditionalCompleteBipartiteGroups:groups,conditionalVectors:conditional,supportAfterEveryDeletionPossibleCohortSizes:{one:[1,2],two:[0,1]},minStrictlyNegativeAndSinglySupported:Math.max(0,3+(2*5-7)-5),actualGraphScoresOrReadingVerified:false}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0","813845e88226fcc857e80697fb4af939e4b31321daa15e1edbee92c7f47d4b0f","1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==6)throw Error('usage: pass C245 and C268 expected/method pairs');
const inputs=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong frozen predecessor');return b});
const read=x=>x.toString('utf8').trim().split('\n').map(s=>JSON.parse(s));
const pairData=read(inputs[0]),herb=read(inputs[2])[0],sum=x=>x.reduce((a,b)=>a+b,0),inf=1e9;
function solveGroup(rows,objective=()=>1){
 const a=rows.slice().sort((x,y)=>x.n-y.n),N=a.length,n=N+3,S=N+1,T=N+2;
 const edges=Array.from({length:n},()=>[]);
 function add(u,v,cap,c){const q={v,cap,c,back:edges[v].length};edges[v].push({v:u,cap:0,c:-c,back:edges[u].length});edges[u].push(q);}
 const masks=new Map();
 for(let k=1;k<=Math.max(...a.map(x=>Math.floor(5*x.n/4)));k++){
  const j=a.flatMap((x,i)=>4*k>=3*x.n&&4*k<=5*x.n?[i]:[]);
  if(j.length){const l=j[0],r=j.at(-1)+1;if(r-l!==j.length)throw Error('not contiguous');
    masks.set(l+','+r,[l,r]);}
 }
 for(const [l,r] of masks.values())add(l,r,inf,objective(r-l));
 const b=[...a.map(x=>x.c),0].map((x,i)=>x-(i?a[i-1].c:0));let goal=0;
 for(const [i,d] of b.entries())if(d>0){add(S,i,d,0);goal+=d}else if(d<0)add(i,T,-d,0);
 let flow=0,cost=0;
 while(flow<goal){
  const p=Array(n).fill(-1),j=Array(n).fill(-1),d=Array(n).fill(inf);d[S]=0;
  for(let it=0;it<n-1;it++)for(let u=0;u<n;u++)if(d[u]<inf)for(const [k,e] of edges[u].entries())if(e.cap>0&&d[u]+e.c<d[e.v]){
   d[e.v]=d[u]+e.c;p[e.v]=u;j[e.v]=k;
  }
  if(p[T]<0)return null;
  let amt=goal-flow;for(let v=T;v!==S;v=p[v])amt=Math.min(amt,edges[p[v]][j[v]].cap);
  for(let v=T;v!==S;v=p[v]){const e=edges[p[v]][j[v]];e.cap-=amt;edges[v][e.back].cap+=amt}
  flow+=amt;cost+=amt*d[T];
 }
 return cost;
}
function parts(a){
 if(!a.length)return [[]];const [x,...xs]=a;
 return parts(xs).flatMap(q=>[[[x],...q],...q.map((_,i)=>q.map((y,k)=>k===i?[x,...y]:y))]);
}
const F=[()=>1,len=>+(len>1),len=>+(len>1)+1,len=>300*+(len>1)+1,...Array.from({length:6},(_,B)=>len=>len*(len-1)/2+B)];
function bruteVector(rows){
 const a=rows.slice().sort((x,y)=>x.n-y.n),n=a.length,E=Array.from({length:n},()=>[]);
 for(let k=1;k<=Math.max(...a.map(x=>Math.floor(5*x.n/4)));k++){
  const p=a.flatMap((x,i)=>4*k>=3*x.n&&4*k<=5*x.n?[i]:[]);
  if(p.length&&!E[p[0]].includes(p.at(-1)+1))E[p[0]].push(p.at(-1)+1);
 }
 const memo=new Map();
 function rec(r){
  const j=r.findIndex(y=>y>0);
  if(j<0)return Array(F.length).fill(0);
  const code=r.join(',');if(memo.has(code))return memo.get(code);
  let best=null;
  for(const k of E[j]){
   if(r.slice(j,k).includes(0))continue;
   const z=rec(r.map((v,i)=>i>=j&&i<k?v-1:v));if(z===null)continue;
   const v=z.map((a,i)=>a+F[i](k-j));best=best===null?v:v.map((x,i)=>Math.min(x,best[i]));
  }
  memo.set(code,best);return best;
 }
 return rec(a.map(x=>x.c));
}
const report={};
for(const [i,[edition,rows]] of pairData.entries()){
 if(rows.length!==9||new Set(rows.map(r=>r[1])).size!==9||rows.some(r=>r[7]===null))throw Error('target-universe gate');
 const cap=herb.versions[i].allH-rows.length;
 if(cap!==120||edition!==['ZL','IT','RF'][i])throw Error('different edition bounds');
 const selected=rows.slice(2,7);
 if(new Set(selected.map(r=>r[0])).size!==1||selected.some(r=>r[3]!==2||r[5]||r[6]||r[7][1]))throw Error('different short-label controls');
 const a=selected.map((r,i)=>({i,n:r[4],c:r[7][0]})),uses=sum(a.map(r=>r.c)),P=a.map(r=>[Math.ceil(3*r.n/4),Math.floor(5*r.n/4)]);
 const maxFacesPerLength=Math.max(...Array.from({length:Math.max(...P.map(x=>x[1]))+1},(_,n)=>P.filter(([a,b])=>a<=n&&n<=b).length));
 let lowerTwoDisjoint=0,compatiblePairs=0;
 for(const [i,[s,t]] of P.entries())for(const [j,[x,y]] of P.entries())if(i<j){
   if(t<x||y<s)lowerTwoDisjoint=Math.max(lowerTwoDisjoint,a[i].c+a[j].c);else compatiblePairs++;
 }
 const candidatePartitions=parts(a), cache=new Map(), possible=[];
 for(const q of candidatePartitions){
    const vectors=q.map(z=>{
      const key=z.map(r=>r.i).join(',');
      if(!cache.has(key)){
        const a=F.map(o=>solveGroup(z,o)),b=bruteVector(z);
        if(String(a)!==String(b??F.map(()=>null)))throw Error('flow versus independent count-DP disagreement');
        cache.set(key,b);
      }
      return cache.get(key);
    });
    if(vectors.some(v=>v===null))continue;
    const opt=F.map((_,i)=>sum(vectors.map(x=>x[i])));
    if(opt[0]>cap)continue;
    if(uses>=300)throw Error('scalar priority insufficient');
    possible.push({numberOfCurrierGroups:q.length,
     minU:opt[0], reuseOnlyMinimum:opt[1], RPlusUMinimum:opt[2], reuseLowerBound:Math.max(opt[1],opt[2]-cap),
     lexicographicFeasibleCandidate:[Math.floor(opt[3]/300),opt[3]%300],
     cooccurrenceBound:Math.max(...opt.slice(4).map((x,B)=>x-B*cap))});
 }
 const leastReused=Math.min(...possible.map(x=>x.reuseLowerBound)),
  witnesses=possible.map(q=>q.lexicographicFeasibleCandidate).filter(([R,U])=>U<=cap&&R===leastReused);
 if(!witnesses.length)throw Error('relaxed-model lower bound not attained');
 const cooc=Math.min(...possible.map(x=>x.cooccurrenceBound));
 report[edition]={C524:{referenceUses:uses,panelWordCountWindows:P,referenceCountByTarget:a.map(x=>x.c),
  maxUsesPerReferenceFaceFromLength:maxFacesPerLength,eligibleReferenceFaceCap:cap,
  simpleReusedReferenceFacesLowerBound:Math.ceil((uses-cap)/(maxFacesPerLength-1))},
  C525:{distinctReferenceFaceBounds:[lowerTwoDisjoint,cap],completeHitsAmongDistinctFaces:0},
  C526:{checkedPartitionCount:candidatePartitions.length,checkedNonemptySubsetsByTwoMethods:cache.size,
    numberOfPartitionsNotExcludedByExactlyMatchedLengthsAndCap:possible.length,
    numberOfPossibleUnlabeledCurrierGroups:[...new Set(possible.map(z=>z.numberOfCurrierGroups))].sort(),
    minDistinctReferenceFacesInAnonymousModel:Math.min(...possible.map(z=>z.minU))},
  C527:{minReusedReferenceFacesInAnonymousModel:leastReused,attainingAnonymousDistinctReferenceFaceCounts:[...new Set(witnesses.map(w=>w[1]))].sort((a,b)=>a-b)},
  C528:{cooccurrenceLowerBound:cooc,targetPairsWithPotentiallyOverlappingLengthWindows:compatiblePairs,
   someTargetPairHasAtLeastThisManySharedControlFaces:Math.ceil(cooc/compatiblePairs)}};
}
console.log(JSON.stringify({report,modelIsAnonymous:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

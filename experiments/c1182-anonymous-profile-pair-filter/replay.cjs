'use strict';
const indices=Array.from({length:7},(_,i)=>[0,i+1]).concat(Array.from({length:8},(_,i)=>[1,i]));
const shifts=[[1,2,4],[1,4,2],[2,1,4],[2,4,1],[4,1,2],[4,2,1]].map(P=>Array.from({length:8},(_,s)=>P.reduce((z,b,i)=>z+((s>>i&1)?b:0),0)));
const intersect=[3,5,6], byUnion={}, byPair={};
let raw=0, rigidity=0;
function add(group,a,b){group[a]??={};group[a][b]=(group[a][b]??0)+1;}
function inspect(letterB,u,v){
 const C=[0,1,2].map(j=>(letterB>>j&1)+3*(indices[u][1]>>j&1)+2*(indices[v][1]>>j&1));
 const outer=indices.map((_,i)=>i).filter(i=>i!==u&&i!==v);
 const ids=[u,v], size=[3,2];
 function dfs(pos,left,onceA){
  if(onceA>3||onceA+left<3||C.some(x=>x>5||x+left<5))return;
  if(!left){
   raw++;
   const t=Object.fromEntries(ids.map((id,j)=>[indices[id].join(','),size[j]]));
   if(shifts.slice(1).some(P=>P[letterB]===letterB&&ids.every(id=>{
    const [a,b]=indices[id];return t[[a,b]]===t[[a,P[b]]];
   })))return;
   rigidity++;
   let o=+(letterB!==0), triple=+(letterB===7);
   const pair=intersect.map(k=>+((letterB&k)===k));
   ids.forEach((id,j)=>{
    const [a,b]=indices[id], n=size[j];o+=a&&b?n:0;triple+=b===7?n:0;
    intersect.forEach((m,i)=>{if((b&m)===m)pair[i]+=n;});
   });
   if(new Set(pair).size!==2)return;
   const key=pair.sort((a,b)=>a-b).join(',');
   add(byUnion,o,key);add(byPair,key,[o,triple,+(letterB!==0)].join(','));
   return;
  }
  for(let i=pos;i+left<=outer.length;i++){
   const id=outer[i],[a,b]=indices[id];
   ids.push(id);size.push(1);
   C.forEach((_,j)=>{C[j]+=b>>j&1;});dfs(i+1,left-1,onceA+a);
   C.forEach((_,j)=>{C[j]-=b>>j&1;});size.pop();ids.pop();
  }
 }
 dfs(0,5,3*indices[u][0]+2*indices[v][0]);
}
for(let m=0;m<8;m++)for(let i=0;i<indices.length;i++)for(let j=0;j<indices.length;j++)if(i!==j)inspect(m,i,j);
const count=list=>Object.values(list).reduce((s,n)=>s+n,0), sums=Object.values(byUnion).map(count);
const n=sums.reduce((a,b)=>a+b,0);
const sorted=(x)=>Object.fromEntries(Object.entries(x).sort().map(([k,v])=>[k,Object.fromEntries(Object.entries(v).sort())]));
if(raw!==1200||rigidity!==1110||sums.join()!=='6,12,246,360'||n%6)throw Error('profile counts');
if(Object.keys(byPair).filter(k=>k.startsWith('0,')).join()!=='0,2,2'||Object.keys(byPair['0,2,2']).join()!=='4,0,1')throw Error('anonymous disjoint class');
if(Object.keys(byUnion[2]).join()!=='2,2,4'||Object.keys(byPair['2,2,4']).join()!=='2,2,0')throw Error('anonymous exactly two class');
const out={
 C1182:{unfilteredOriented:raw,afterFixedSymmetryGate:rigidity,unorderedAfterGate:rigidity/6},
 C1183:{pairIntersectionEqualityShape:'exactly two equal; one different',filteredOriented:n,filteredIgnoringBOrder:n/6},
 C1184:{orientedCountsByNumberDistinctASymbolsInB:[...sums],orientedCountsBySharedAAndSortedBPairOverlaps:sorted(byUnion)},
 C1185:{ifDisjointBPair:{BPairOverlapsSorted:[0,2,2],AClassesInBUnion:4,BTripleCommon:0}},
 C1186:{ifAndOnlyIfAClassesInBUnionExactlyTwo:{BPairOverlapsSorted:[2,2,4],BTripleCommon:2,doubledAClassInBUnion:false}},
 C1187:{anonymousConstructionOnly:true,actualPhysicalLabelsOrReadings:0,sourceFilesRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

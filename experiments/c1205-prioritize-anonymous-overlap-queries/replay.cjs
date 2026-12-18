'use strict';
const R=[];
const pair=[3,5,6], vals=Array.from({length:15},(_,j)=>j+1), C=Array(16).fill(0);
const perms=[[1,0,2],[0,2,1],[2,1,0],[1,2,0],[2,0,1]];
const bit=(m,j)=>m>>j&1, pc=(m)=>bit(m,0)+bit(m,1)+bit(m,2);
const tr=(x,P)=>(x&8)|P.reduce((acc,a,j)=>acc|(bit(x,a)<<j),0);
for(let u=1;u<=15;u++)for(let v=1;v<=15;v++)if(u!==v)for(let d=0;d<8;d++){
 C[u]=3;C[v]=2;
 const assigned=[u,v], totals=[0,1,2,3].map(j=>3*bit(u,j)+2*bit(v,j)+(j<3?bit(d,j):0));
 const target=[5,5,5,3];
 function dfs(lo,k){
  if(totals.some((n,j)=>n>target[j]||n+k<target[j]))return;
  if(k===0){
   if(perms.some(P=>tr(d,P)===d&&assigned.every(x=>C[x]===C[tr(x,P)])))return;
   const q=pair.map(m=>+((d&m)===m)+assigned.reduce((n,x)=>n+(((x&m)===m)?C[x]:0),0));
   if(new Set(q).size!==2)return;
   const tri=+(d===7)+assigned.reduce((n,x)=>n+((x&7)===7?C[x]:0),0);
   const o=+(d!==0)+assigned.reduce((n,x)=>n+((x&8)&&(x&7)?C[x]:0),0);
   if(o!==8-q.reduce((a,b)=>a+b,0)+tri)throw Error('overlap identity');
   R.push({o,q,x:[...q,+!!tri,tri,bit(d,0),bit(d,1),bit(d,2),pc(d),+!!d]});
   return;
  }
  for(let i=lo;i<vals.length;i++){
   const x=vals[i];if(C[x])continue;
   C[x]=1;assigned.push(x);totals.forEach((_,j)=>{totals[j]+=bit(x,j);});
   dfs(i+1,k-1);
   totals.forEach((_,j)=>{totals[j]-=bit(x,j);});assigned.pop();C[x]=0;
  }
 }
 dfs(0,5);C[u]=C[v]=0;
}
if(R.length!==624)throw Error('source-free geometry gate');
function summary(j) {
 const s={};
 for(const r of R){s[r.x[j]]??={};s[r.x[j]][r.o]=(s[r.x[j]][r.o]??0)+1;}
 return s;
}
function classes(rows,key) {
 const A=new Map();for(const r of rows){
  const k=key(r);if(!A.has(k))A.set(k,new Set());A.get(k).add(r.o);
 }return A;
}
const amb=[...classes(R,r=>[...r.q].sort().join()).entries()].filter(x=>x[1].size>1);
if(amb.length!==1||amb[0][0]!=='1,1,3')throw Error('exceptional pair pattern');
const exceptional={};
for(const r of R)if([...r.q].sort().join()==='1,1,3'){exceptional[r.x[3]]??=new Set();exceptional[r.x[3]].add(r.o);}
if([...exceptional[0]].join()!=='3'||[...exceptional[1]].join()!=='4')throw Error('exceptional bit');
const plusMembership=[...classes(R,r=>[...r.q,r.x[5],r.x[6],r.x[7]].join()).values()].filter(o=>o.size>1).length;
const names=['pair12','pair13','pair23','triplePresent','tripleSize','doubledIn1','doubledIn2','doubledIn3','doubledMembershipCount','doubledPresentAnywhere'];
const N=[...new Map(R.map(r=>[[r.o,...r.x].join(),r])).values()];
const all=Array.from({length:N.length},(_,j)=>j),full=(1<<names.length)-1,mem=new Map();
function groups(ids,j) {
 const out=new Map();for(const i of ids){const k=N[i].x[j];if(!out.has(k))out.set(k,[]);out.get(k).push(i);}
 return out;
}
function depth(ids,m) {
 const wanted=N[ids[0]].o;if(ids.every(i=>N[i].o===wanted))return 0;
 const k=m+'|'+ids.join(), cached=mem.get(k);
 if(cached!==undefined)return cached;
 let best=100;
 for(let j=0;j<names.length;j++)if(m>>j&1){
  const g=groups(ids,j);if(g.size<2)continue;
  let worst=0;
  for(const v of g.values()){worst=Math.max(worst,depth(v,m^(1<<j)));if(worst>=best-1)break;}
  best=Math.min(best,1+worst);
 }
 mem.set(k,best);return best;
}
const first=Object.fromEntries(names.map((name,j)=>[name,1+Math.max(...[...groups(all,j).values()].map(g=>depth(g,full^(1<<j))))]));
const fixed=[];
for(let m=1;m<=full;m++){
 const js=names.map((_,j)=>j).filter(j=>m>>j&1);
 if(js.length>4)continue;
 const Z=classes(N,r=>js.map(j=>r.x[j]).join());
 if([...Z.values()].every(s=>s.size===1))fixed.push(js.map(j=>names[j]));
}
if(fixed.length!==2||fixed.some(x=>x.length!==4)||depth(all,full)!==4)throw Error('query family decision size');
const any=summary(9);
const unresolvedWithout=(missing)=>{
 const js=names.map((_,j)=>j).filter(j=>!missing.includes(j));
 return [...classes(N,r=>js.map(j=>r.x[j]).join()).values()].filter(s=>s.size>1).length;
};
const lost=[unresolvedWithout([0]),unresolvedWithout([1]),unresolvedWithout([2]),unresolvedWithout([3,4]),unresolvedWithout([4])];
if(lost.join()!=='10,10,10,12,0')throw Error('unavailability signatures');
const out={
 C1205:{orientedTables:R.length,unorientedTables:R.length/6,doubledPresenceAbsenceBranchesOrientedByO:any,unorientedDoubledAbsentTables:Object.values(any[0]).reduce((a,b)=>a+b,0)/6,unorientedDoubledPresentTables:Object.values(any[1]).reduce((a,b)=>a+b,0)/6},
 C1206:{byDoubledMembershipCountAndO:summary(8),byOneFrozenBMembershipAndO:summary(5)},
 C1207:{sortedPairSizesOnlyAmbiguousShape:amb[0][0].split(',').map(Number),possibleO:[...amb[0][1]].sort(),stillAmbiguousOrientedSignaturesEvenWithAllDoubledMembershipBits:plusMembership},
 C1208:{exceptionalTripleAbsentO:3,exceptionalTriplePresentO:4,anyDisjointPairAlreadyImpliesO:4,identity:'o = 8 - sum of B pair sizes + B triple size'},
 C1209:{minimumFixedQueries:4,minimumAdaptiveWorstCaseQueries:depth(all,full),bestWorstCaseTotalByFirstQuery:first,minimumFixedQuerySets:fixed},
 C1210:{directBUnionSizeWouldDetermineOMinusOffset:7,oneAllThreeOtherASharedBitSufficesAfterDoubledMembershipCount:[0,1,3],thatExtraBitCannotDecideForDoubledMembershipCount:2,ambiguousSignaturesIfAnyOneNamedPairUnavailable:lost.slice(0,3),ambiguousSignaturesIfBothTripleObservationsUnavailable:lost[3],ambiguousSignaturesIfOnlyTripleCountUnavailable:lost[4],measurementsInThisUnit:0,noActualCoordinatesOrLabelsRead:true,independentlyVerifiedManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

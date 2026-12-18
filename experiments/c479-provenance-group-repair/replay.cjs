'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs AUDITED_C371_EXPECTED AUDITED_C371_REPLAY');
const raw=fs.readFileSync(process.argv[2]),src=fs.readFileSync(process.argv[3]);
if(sha(raw)!=='6453437fbe750ee2852cc129d4babe0ef400ced451d26f8980b476e2b6117e8e'||
   sha(src)!=='b9645afa2234d7b7687ccbe590c39cd951f04441631bd6e9fe3666cc71954f00')throw Error('different earlier aggregate or method bytes');
const {c371,c372,c373}=JSON.parse(raw.toString('utf8'));
const a=c371.excludingOne,b=c371.excludingOneAllFourMultiple,i=c371.includingAll,j=c371.includingAllFourMultiple;
if(a.tests!==128||b.tests!==56||a.exactSingle!==1||a.exactCompatible!==1||b.exactCompatible!==0||
   b.exactSingle!==0||a.relaxedMultiple!==1||b.relaxedMultiple!==1||i.tests!==45||j.tests!==14)
 throw Error('unexpected archival groups');
const inside={prefixCount:j.tests,trialCount:b.tests,maxRemovalTrialsPerPrefix:4,newlyWrongAny:b.tests-b.relaxedNone,newlyWrongSingle:b.relaxedSingle};
const outside={prefixCount:i.tests-j.tests,trialCount:a.tests-b.tests,maxRemovalTrialsPerPrefix:3,newlyWrongAny:a.tests-a.relaxedNone-a.exactSingle-inside.newlyWrongAny,newlyWrongSingle:a.relaxedSingle-a.exactSingle-inside.newlyWrongSingle};
function cluster(key){
 const min=Math.ceil(inside[key]/inside.maxRemovalTrialsPerPrefix)+Math.ceil(outside[key]/outside.maxRemovalTrialsPerPrefix);
 const max=Math.min(inside[key],inside.prefixCount)+Math.min(outside[key],outside.prefixCount);
 return {affectedPrefixPositionLower:min,affectedPrefixPositionUpper:max,
  pairwiseDisjointFourHeadingPrefixRangesLower:Math.ceil(min/4),distinctHeadingPositionsLower:min+3};
}
const test=(function coreSearchAudit(){
 function extend(m,b,s,t){
  if((m.has(s)&&m.get(s)!==t)||(b.has(t)&&b.get(t)!==s))return false;
  m.set(s,t);b.set(t,s);return true;
 }
 function clauses(O){
  const C=[];
  for(let i=0;i<O.length;i++)for(let j=0;j<i;j++){
   const a=O[i],b=O[j];
   for(let u=0;u<2;u++)for(let v=0;v<2;v++){
    if(a.region===b.region&&u!==v)continue;
    const x=a.source[u],y=b.source[v];
    if((x===y)===(a.target===b.target))continue;
    const p=(2*a.region+u)^1,q=(2*b.region+v)^1;
    C.push({literals:[p,q],witnesses:[a.id,b.id]});
   }
  }return C;
 }
 function check(n,O,certificate=false){
  const A=Array.from({length:2*n},()=>[]),B=A.map(()=>[]);
  for(const t of clauses(O)){
    const [p,q]=t.literals;
    A[p^1].push([q,t.witnesses]);A[q^1].push([p,t.witnesses]);
    B[q].push(p^1);B[p].push(q^1);
  }
  const seen=A.map(()=>false),fin=[];
  function explore(u){if(seen[u])return;seen[u]=true;for(const [v] of A[u])explore(v);fin.push(u);}
  for(let u=0;u<A.length;u++)explore(u);
  const c=A.map(()=>-1);
  function mark(u,k){if(c[u]!==-1)return;c[u]=k;for(const v of B[u])mark(v,k);}
  let k=0;while(fin.length){const u=fin.pop();if(c[u]===-1)mark(u,k++);}
  function path(s,t){
    const q=[s],prev=new Map([[s,null]]);
    for(let i=0;i<q.length&&!prev.has(t);i++)for(const [v,w] of A[q[i]]) if(!prev.has(v)){prev.set(v,{u:q[i],w});q.push(v);}
    if(!prev.has(t))throw Error('SCC witness path unavailable');
    const ids=[];
    while(t!==s){const p=prev.get(t);ids.push(...p.w);t=p.u;}
    return ids;
  }
  for(let u=0;u<A.length;u+=2)if(c[u]===c[u+1]){
    if(!certificate)return {consistent:false};
    const ids=[...new Set([...path(u,u+1),...path(u+1,u)])].sort((a,b)=>a-b);
    if(check(n,O.filter(a=>ids.includes(a.id)),false).consistent)throw Error('unsound extracted observation core');
    return {consistent:false,internalCore:ids};
  }
  return {consistent:true};
 }
 function repair(n,O,k){
  let nodes=0;const memo=new Map;
  function visit(S,r){
    const key=S.map(x=>x.id).join(',')+'|'+r;if(memo.has(key))return memo.get(key);
    nodes++;
    const q=check(n,S,true);
    const can=q.consistent || (r>0&&q.internalCore.some(i=>visit(S.filter(x=>x.id!==i),r-1)));
    memo.set(key,can);return can;
  }
  return {can:visit(O,k),nodes};
 }
 function brute(n,O,k){
  let checked=0,feasible=false;
  for(let drop=0;drop<(1<<O.length);drop++){
    let d=0;for(let u=drop;u;u&=u-1)d++;
    if(d>k)continue;
    for(let mode=0;mode<(1<<n);mode++){
       checked++;
       const m=new Map,b=new Map;
       if(O.every((o,j)=>drop&(1<<j)||extend(m,b,o.source[mode>>o.region&1],o.target)))feasible=true;
    }
  }return {feasible,checked};
 }

 function pop(m){let c=0;for(let z=m;z;z&=z-1)c++;return c;}
 function validSets(o,mask){return o.support.filter(t=>(t&mask)===0);}
 function active(O,mask){return O.filter(o=>validSets(o,mask).length);}
 function exactGroup(N,O,G,k,refine){
   let nodes=0,certificates=0,rootCandidates=null;
   const full=(1<<G)-1;
   function rec(mask,left){
     nodes++;
     const S=active(O,mask),c=check(N,S,true);
     if(c.consistent)return true;
     if(left===0)return false;
     let union=0,forced=0;
     for(const id of c.internalCore){
       const o=S.find(a=>a.id===id),L=validSets(o,mask);
       if(!L.length)throw Error('inactive observation in proof');
       union|=L[0];forced|=L.reduce((a,b)=>a&b,full);
     }
     if(union&mask||forced&~union||check(N,active(O,full&~union),false).consistent)throw Error('group provenance proof');
     certificates++;
     const branch=refine&&left===1?forced:union;
     if(mask===0)rootCandidates=pop(branch);
     for(let j=0;j<G;j++)if((branch&(1<<j))&&rec(mask|(1<<j),left-1))return true;
     return false;
   }
   return {ok:rec(0,k),nodes,certificates,rootCandidates};
 }
 function bruteGroups(N,O,G,k){
   let subsets=0,directAssignments=0,ok=false;
   for(let mask=0;mask<(1<<G);mask++)if(pop(mask)<=k){
      subsets++;const d=brute(N,active(O,mask),0);directAssignments+=d.checked;if(d.feasible)ok=true;
   }
   return {subsets,directAssignments,ok};
 }
 let state=0x479480c0;
 const rand=n=>(state^=state<<13,state^=state>>>17,state^=state<<5,(state>>>0)%n);
 const counts={artificialCases:0,decisions:0,groupSubsetsBrute:0,assignmentChecksBrute:0,plainNodes:0,refinedNodes:0,plainCertificates:0,refinedCertificates:0};
 for(let i=0;i<600;i++){
   const N=1+rand(4),G=2+rand(5),O=Array.from({length:2+rand(8)},(_,id)=>{
     const support=Array.from({length:rand(4)},()=>rand(13)===0?0:(1<<rand(G))|(rand(2)?1<<rand(G):0));
     return {id,region:rand(N),source:[rand(5),rand(5)],target:rand(5),support};
   });
   counts.artificialCases++;
   for(let k=0;k<=2;k++){
     const b=bruteGroups(N,O,G,k),p=exactGroup(N,O,G,k,false),q=exactGroup(N,O,G,k,true);
     if(p.ok!==b.ok||q.ok!==b.ok)throw Error('group support search contradicts direct enumeration');
     counts.decisions++;counts.groupSubsetsBrute+=b.subsets;counts.assignmentChecksBrute+=b.directAssignments;
     counts.plainNodes+=p.nodes;counts.refinedNodes+=q.nodes;counts.plainCertificates+=p.certificates;counts.refinedCertificates+=q.certificates;
   }
 }
 const make=a=>a.map(([s,t,support],id)=>({id,region:0,source:[s,s],target:t,support}));
 const duplicate=make([[0,0,[1]],[0,0,[1]],[0,1,[2]],[0,1,[2]]]);
 const overlapCores=make([[0,0,[1]],[0,1,[2]],[1,2,[1]],[1,3,[4]]]);
 const alternate=make([[0,0,[1,2]],[0,1,[4]]]);
 const two=make([[0,0,[1,2]],[0,1,[0]]]);
 const fixture={
  duplicated:{oneSlot:repair(1,duplicate,1).can,oneGroup:exactGroup(1,duplicate,2,1,true).ok},
  disjointObservationProofsSharedSource:{oneSlot:repair(1,overlapCores,1).can,oneGroup:exactGroup(1,overlapCores,3,1,true).ok},
  alternativeSupports:{plainCandidateCount:exactGroup(1,alternate,3,1,false).rootCandidates,
       exactSingleDeleteCandidateCount:exactGroup(1,alternate,3,1,true).rootCandidates},
  immutableCounterpart:{oneGroup:exactGroup(1,two,2,1,true).ok,twoGroups:exactGroup(1,two,2,2,true).ok}
 };
 if(JSON.stringify(fixture)!==JSON.stringify({duplicated:{oneSlot:false,oneGroup:true},
  disjointObservationProofsSharedSource:{oneSlot:false,oneGroup:true},
  alternativeSupports:{plainCandidateCount:2,exactSingleDeleteCandidateCount:1},immutableCounterpart:{oneGroup:false,twoGroups:true}}))
   throw Error('assigned provenance contrast failed');
 return {counts,fixture};
});
const n=i.tests,history=4;
// The paired method pin is the reviewed loop over the same consecutive 45 queries.
if(n!==45||c372.D1.E.all[0]!==n||c373.eras.D1.all[0]!==n||c373.error.D1.all[0]!==n)
 throw Error('unexpected known comparison query counts');
const nearby=Array.from({length:history},(_,i)=>n-(i+1)),crossing=nearby.reduce((a,b)=>a+b,0);
const purgedMaximum=Math.floor((n+history)/(history+1));
console.log(JSON.stringify({c479C480Synthetic:test(),
 c481ExistingLatinControl:{insideAllFourAlternatives:inside,outsideAllFourAlternatives:outside,
  anyNewlyAcceptedWrong:cluster('newlyWrongAny'),newlyUniqueWrong:cluster('newlyWrongSingle'),
  noIndependentSampleClaim:true},
 c482TrialWindowOverlap:{consecutiveQueries:n,anchorPositionsPerQuery:history,holdoutInLaterPrefixCountsByDisplacement:nearby,
  priorHeldToLaterPrefixCases:crossing,distinctHeldPositionsEverReusedInAnotherPrefix:n-1,
  anchorAppearancesEarlierThanAllHeld:n*history-crossing,maxDisjointFivePositionWindows:purgedMaximum,purgedSubsetPerformanceComputed:false},
 originalDataRead:false,genuineManuscriptAnchorsObserved:0}));

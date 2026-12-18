'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs AUDITED_C371_EXPECTED AUDITED_C371_REPLAY');
const input=fs.readFileSync(process.argv[2]),method=fs.readFileSync(process.argv[3]);
if(sha(input)!=='6453437fbe750ee2852cc129d4babe0ef400ced451d26f8980b476e2b6117e8e'||sha(method)!=='b9645afa2234d7b7687ccbe590c39cd951f04441631bd6e9fe3666cc71954f00')throw Error('different earlier control aggregate or methodology bytes');
const runSynthetic=(function coreSearchAudit(){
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
    if(ids.length>8*n-4)throw Error('simple path witness length overflow');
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
 let state=0x47047156;
 const rand=q=>(state^=state<<13,state^=state>>>17,state^=state<<5,(state>>>0)%q);
 const z={artificialInstances:0,decisionComparisons:0,bruteDirectionSubsetChecks:0,coreGuidedDecisionNodes:0,rootsWithCertificate:0};
 for(let trial=0;trial<840;trial++){
   const n=1+rand(5),m=1+rand(9);
   const obs=Array.from({length:m},(_,id)=>({id,region:rand(n),source:[rand(5),rand(5)],target:rand(6)}));
   z.artificialInstances++;
   if(!check(n,obs,true).consistent)z.rootsWithCertificate++;
   for(const k of [0,1,2]){
      const b=brute(n,obs,k),a=repair(n,obs,k);z.decisionComparisons++;
      if(a.can!==b.feasible)throw Error('core-guided search missed a deletion subset');
      z.bruteDirectionSubsetChecks+=b.checked;z.coreGuidedDecisionNodes+=a.nodes;
   }
 }
 const obs=(O)=>O.map(([r,a,b,t],id)=>({id,region:r,source:[a,b],target:t}));
 const triple=obs([[0,0,0,0],[0,0,0,1],[0,0,0,2]]);
 const duplicate=obs([[0,0,0,0],[0,0,0,0],[0,0,0,1],[0,0,0,1]]);
 const disjoint=obs([[0,0,0,0],[0,0,0,1],[1,1,1,2],[1,1,1,3]]);
 const odd=obs([[0,0,1,10],[1,1,0,10],[0,2,3,11],[2,3,2,11],[1,4,5,12],[2,5,4,12]]);
 function profile(n,S){return [0,1,2].map(k=>repair(n,S,k).can);}
 const fixtures={pairwiseIntersectingConflictCores:profile(1,triple),duplicateClauseOrigins:profile(1,duplicate),
  disjointConflictCores:profile(2,disjoint),syntheticOddCycle:profile(3,odd)};
 if(JSON.stringify(fixtures)!==JSON.stringify({pairwiseIntersectingConflictCores:[false,false,true],duplicateClauseOrigins:[false,false,true],
  disjointConflictCores:[false,false,true],syntheticOddCycle:[false,true,true]}))throw Error('designed contradiction fixture mismatch');
 const one=check(2,disjoint,true);
 if(one.consistent||check(2,disjoint.filter(o=>!one.internalCore.includes(o.id)),true).consistent)throw Error('expected disjoint proof');
 const simple=check(1,triple,true);
 if(simple.consistent||!check(1,triple.filter(o=>!simple.internalCore.includes(o.id)),true).consistent)throw Error('expected no disjoint proof in three observations');
 const sharp=obs([[0,0,1,0],[0,0,2,1],[0,4,3,2],[0,5,3,3]]);
 const cert=check(1,sharp,true);
 if(cert.consistent||cert.internalCore.length!==4||!sharp.every(a=>check(1,sharp.filter(x=>x.id!==a.id),false).consistent))
   throw Error('sharp four-observation witness fixture mismatch');
 return {z,fixtures,foundDisjointCorePairInFixture:true,noDisjointCoreForThreeObservationFixture:true,
    oneVariableTightSynthetic:{witnessSize:cert.internalCore.length,everySingleRemovalSatisfiable:true}};
});
const c=JSON.parse(input.toString('utf8')).c371;
const i=c.includingAll,j=c.includingAllFourMultiple,s=c.excludingOne,f=c.excludingOneAllFourMultiple;
if(i.tests!==45||j.tests!==14||s.tests!==128||f.tests!==56||s.exactCompatible!==1||s.exactSingle!==1||
 f.exactCompatible!==0||f.exactSingle!==0||s.relaxedMultiple!==1||f.relaxedMultiple!==1||
 i.relaxedNone!==0||j.relaxedNone!==0)throw Error('unverified paired transition premises');
const newAny=s.tests-s.relaxedNone-s.exactSingle, newUnique=s.relaxedSingle-s.exactSingle;
if(newAny!==newUnique+1||f.tests-f.relaxedNone!==f.relaxedSingle+f.relaxedMultiple)throw Error('inconsistent transition totals');
const leaveWrong={
   trials:s.tests,newlyAcceptedWrong:newAny,newlyUniqueWrong:newUnique,newlyMultipleWrong:1,
   priorStrictWrongStillUnique:1,
   allFourAlternativesSubset:{trials:f.tests,newlyUniqueWrong:f.relaxedSingle,newlyMultipleWrong:f.relaxedMultiple},
   outsideSubset:{trials:s.tests-f.tests,newlyUniqueWrong:newUnique-f.relaxedSingle,newlyMultipleWrong:s.relaxedMultiple-f.relaxedMultiple}
};
const includeTrue={trials:i.tests,uniqueToMultiple:i.exactSingle-i.relaxedSingle,
  allFourAlternativesSubset:{trials:j.tests,uniqueToMultiple:j.exactSingle-j.relaxedSingle},
  outsideSubset:{trials:i.tests-j.tests,uniqueToMultiple:i.exactSingle-i.relaxedSingle-j.exactSingle+j.relaxedSingle}};
console.log(JSON.stringify({c470C471C472Synthetic:runSynthetic(),
 c473AuditedKnownControlTransitions:{removeTrueCandidate:leaveWrong,retainTrueCandidate:includeTrue,individualTransitionIdentitiesRecovered:false},
 originalDataRead:false,genuineManuscriptAnchorsObserved:0}));

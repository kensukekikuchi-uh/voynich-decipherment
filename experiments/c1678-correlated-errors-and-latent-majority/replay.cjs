'use strict';
const P={2:[[2],[1,1]],3:[[3],[2,1],[1,1,1]],4:[[4],[3,1],[2,2],[2,1,1],[1,1,1,1]]};
const panels=[{ks:[2,...Array(24).fill(3)],d:10,m:0,p:0},{ks:Array(18).fill(4),d:30,m:0,p:0},{ks:[2,...Array(6).fill(3)],d:9,m:2,p:4}];
const choose2=k=>k*(k-1)/2;
const series=n=>Array.from({length:n},(_,i)=>i);
const distinct=x=>[...new Set(x)].sort((a,b)=>a-b);
const span=xs=>[Math.min(...xs),Math.max(...xs)];
const unpack=s=>s.split(',').map(Number);
// State: pair discrepancies, multiword sites, pairs involving a multiword form,
// wrong admitted records, actual wrong strict-majority sites, affected sites and vulnerable sites.
const run=(panel, outside,same)=>{
 let state=new Set(['0,0,0,0,0,0,0']);
 for(const k of panel.ks){
  let actions=[];
  for(const p of P[k]){
   const d=choose2(k)-p.reduce((n,s)=>n+choose2(s),0);
   const candidates=[...p.keys(),...(outside?[-1]:[])].map(i=>{
    const e=k-(p[i]||0);
    const falseMaj=p[0]*2>k&&i!==0?1:0;
    return {i,e,falseMaj};}).filter(({i,e})=>e<=2&&(!same||e<2||p.some((s,j)=>j!==i&&s===2)));
   const vuln=candidates.some(x=>x.falseMaj===1)?1:0;
   for(let m=0;m<=p.filter(s=>s===1).length;m++){
    if(m&&panel.m===0)continue;
    const pairs=choose2(k)-choose2(k-m);
    for(const {e,falseMaj} of candidates)
     actions.push([d,Number(m>0),pairs,e,falseMaj,Number(e>0),vuln]);
   }
  }
  const nxt=new Set();
  for(const key of state){const v=unpack(key);
   for(const a of actions){
    const t=v.map((x,i)=>x+a[i]);
    if(t[0]<=panel.d&&t[1]<=panel.m&&t[2]<=panel.p)nxt.add(t.join(','));
   }
  }state=nxt;
 }
 return [...state].map(unpack).filter(x=>x[0]===panel.d&&x[1]===panel.m&&x[2]===panel.p).map(x=>x.slice(3));
};
const combine=(x,y)=>{
 const r=new Set();
 for(const a of x)for(const b of y)r.add(a.map((v,i)=>v+b[i]).join(','));
 return [...r].map(unpack);
};
const caseRows=[];
for(const outside of [false,true])for(const same of [false,true]){
 const pp=panels.map(p=>run(p,outside,same));
 const all=pp.reduce(combine);
 const errors=distinct(all.map(z=>z[0])), wrongMajority=distinct(all.map(z=>z[1]));
 caseRows.push({outside,same,wrongRecords:span(errors),wrongMajority:span(wrongMajority),marginalIntegersComplete:errors.length===errors.at(-1)-errors[0]+1&&wrongMajority.length===wrongMajority.at(-1)-wrongMajority[0]+1,affected:span(all.map(z=>z[2])),vulnerable:distinct(all.map(z=>z[3])),r2WrongRecords:distinct(pp[1].map(z=>z[0])),r2WrongMajority:distinct(pp[1].map(z=>z[1])),withSinglesWrongRecords:span([errors[0],errors.at(-1)+(outside?11:0)])});
}
console.log(JSON.stringify({comparableSites:panels.reduce((n,p)=>n+p.ks.length,0),comparableRecords:panels.reduce((n,p)=>n+p.ks.reduce((x,k)=>x+k,0),0),singleAdmittedRecords:11,conditionalRows:caseRows,actualWrongRecordOrIndependentTruthVerified:false}));

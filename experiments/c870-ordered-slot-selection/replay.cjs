'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pin=["e35a74a7f48551be11ee3b26746bf2d8ed0900ee883780b613f67b9d02e27973","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4"];
if(process.argv.length!==4)throw new Error('pass old C744 and C750 expected aggregates');
const input=process.argv.slice(2).map((p,i)=>{
 const b=fs.readFileSync(p);
 if(crypto.createHash('sha256').update(b).digest('hex')!==pin[i])throw new Error('wrong pinned file '+i);
 return Object.assign({},...b.toString('utf8').trim().split('\n').map(JSON.parse));
});
function orders6(ms){
  const fq=new Map();
  for(const x of [...ms,...Array(6-ms.length).fill(0)])fq.set(x,(fq.get(x)||0)+1);
  const out=[];
  function f(pre){
    if(pre.length===6){out.push(pre);return;}
    for(const [x,n] of fq)if(n){fq.set(x,n-1);f([...pre,x]);fq.set(x,n);}
  }
  f([]);
  return out;
}
function perm(a){return a.length?a.flatMap((v,i)=>perm(a.filter((_,j)=>j!==i)).map(row=>[v,...row])):[[]];}
function exactTables(){
 const parts=[[2,1,1,1],[1,1,1,1,1],[1,1,1,1,1],[1,1,1,1,1]];
 const opts=parts.map(p=>{
  const pool=[0,...new Set(p)], res=[];
  for(const a of pool)for(const b of pool){
   const q=[...p];let ok=true;
   for(const [n,k] of [[a,3],[b,2]])if(n)for(let i=0;i<k;i++){
     const j=q.indexOf(n);if(j<0)ok=false;else q.splice(j,1);
   }
   if(ok)res.push({a,b,extras:orders6(q)});
  }
  return res;
 });
 const tables=[];
 function rec(i,A,B,paths){
  if(i<4){for(const op of opts[i])rec(i+1,[...A,op.a],[...B,op.b],[...paths,op.extras]);return;}
  if(!A.some(Boolean)||!B.some(Boolean)||A.join(',')===B.join(','))return;
  const rejects=new Set([A.join(','),B.join(','),'0,0,0,0']);
  function known(s,P){
   if(s===4){
    const w=P.map(z=>z.join(','));
    if(new Set(w).size!==6||w.some(v=>rejects.has(v)))return;
    tables.push([A,B,...P]);
    return;
   }
   for(const v of paths[s]){
     if(P.some((r,j)=>j>0&&r.join(',')===P[j-1].join(',')&&v[j]<v[j-1]))continue;
     known(s+1,P.map((r,j)=>[...r,v[j]]));
   }
  }
  known(0,Array.from({length:6},()=>[]));
 }
 rec(0,[],[],[]);
 return tables;
}
function add(o,k,v=1){o[k]=(o[k]||0)+v;}
function compute(priShape,priCount){
 const sy=perm([1,2,3]).filter(x=>x.join('')!=='123').map(z=>[0,...z]);
 const all=exactTables();
 const kept=all.filter(t=>{
   const W=[t[0],t[0],t[0],t[1],t[1],...t.slice(2)];
   const profile=q=>W.map(r=>q.map(i=>r[i]).join(',')).sort().join('|');
   const p=profile([0,1,2,3]);
   return sy.every(q=>profile(q)!==p);
 });
 if(String(priCount.C755.profileTableCountsBeforeAndAfterSymmetryFilter)!==String([all.length,kept.length]))throw new Error('prior condition mismatch');
 if(JSON.stringify(priCount.C751.singleWordShapesInFrozenRelativeOrder)!=='[[2,1,1,1],[1,1,1,1,1],[1,1,1,1,1],[1,1,1,1,1]]'||priShape.C744.orderedLocalRepetitionSignaturePattern.join(',')!=='A,B,B,B')throw new Error('prior shape mismatch');
 const pop=n=>n?1+pop(n&(n-1)):0;
 const C=Array(16).fill(0),E=Array(16).fill(0),support={},erasureMin={},groups={},byAshared={},joints={},conditioned={};
 let anyA2B=0, everyA2B=0;
 for(const t of kept){
   const [T,D]=t, a=T.reduce((q,v,i)=>q|(v?1<<i:0),0), b=D.reduce((q,v,i)=>q|(v?1<<i:0),0);
   const ax=pop(a),by=pop(b),joint=pop(a&b),ok=ax>=2&&by>=2;
   const TR=[ax,by,joint].join(',');
   add(support,TR);
   add(joints,joint);
   let mn=Infinity;
   const p=[7,11,13].map(m=>!!(a&m)&&!!(b&m));
   anyA2B+=+p.some(Boolean);everyA2B+=+p.every(Boolean);
   for(let m=0;m<16;m++){
     if((a&m)&&(b&m))C[m]++;
     if(pop(a&m)>=2&&pop(b&m)>=2){E[m]++;mn=Math.min(mn,pop(m));}
   }
   add(erasureMin,Number.isFinite(mn)?mn:'impossible');
   const g=[+((a&1)>0),+((b&1)>0)].join(',');
   const row=groups[g]??{count:0,supports:{},jointSlotPossible:0,oneErasedSlotCouldBeTolerated:0,coveredByAllB:0};
   row.count++;add(row.supports,TR);row.jointSlotPossible+=+(joint>0);row.oneErasedSlotCouldBeTolerated+=+ok;row.coveredByAllB+=+((a&14)>0&&(b&14)>0);
   groups[g]=row;
   const W=[t[0],t[0],t[0],t[1],t[1],...t.slice(2)];
   const cross=W.filter(p=>p[0]>0&&p.slice(1).some(x=>x>0)).length;
   const cr=byAshared[cross]??{};add(cr,g);
   byAshared[cross]=cr;
   const ct=conditioned[cross]??{candidateTables:0,coverage:Array(16).fill(0)};ct.candidateTables++;
   for(let mask=0;mask<16;mask++)if((a&mask)&&(b&mask))ct.coverage[mask]++;
   conditioned[cross]=ct;
 }
 if([joints[0],joints[1],C[14],erasureMin[3],erasureMin[4],erasureMin.impossible,E[14],E[15],groups['1,0'].count].join(',')!=='1056,54,1080,18,36,1056,18,54,6')throw new Error('new count crosscheck');
 const plan=Object.entries(conditioned).map(([cross,v])=>{
   const masks=v.coverage.map((c,i)=>c===v.candidateTables?i:-1).filter(i=>i>=0);
   const wordCount=Math.min(...masks.map(pop));
   return {sharedSourceTypes:Number(cross),wordCount,smallestPresetMasks:masks.filter(i=>pop(i)===wordCount)};
 });
 return [
  {C870:{abstractTables:[all.length,kept.length],oneWordCanCoverBothClasses:joints[1],noOneWordCanCoverBothClasses:joints[0],coveringCountsByFourSlotBitmask:C,supportPatternCounts:support,anySelectedAAndTwoBCount:anyA2B,everyChoiceOfAAndTwoBCount:everyA2B,actualSupportUnknown:true}},
  {C871:{maskCoverageAfterAnyOneErasure:E,minimumFixedSelectionSizesForOneErasedWholeSlot:erasureMin,actualSupportAndAnswersUnknown:true}},
  {C872:{countsConditionedOnClassPresenceInA:groups,actualClassPresenceInA:null}},
  {C873:{groupPresenceInAConditionedOnDistinctSharedTypesBetweenAAndUnionB:byAshared,actualSharedTypes:null}},
  {C874:{guaranteedFixedOrderedWholeWordSelectionsConditionalOnSharedCount:plan,actualSharedCountAndAnswersUnknown:true}}
 ];
}

for(const out of compute(...input))console.log(JSON.stringify(out));

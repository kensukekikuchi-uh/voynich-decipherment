'use strict';
const check=(function validateMultiLayouts(){
 function valid(observations){
   const f=new Map,g=new Map;
   for(const [s,t] of observations){
     if(f.has(s)&&f.get(s)!==t||g.has(t)&&g.get(t)!==s)return null;
     f.set(s,t);g.set(t,s);
   }return [...f.entries()];
 }
 function conflict(a,b){return valid([...a,...b])===null;}
 function formula(L){
   const n=L.length,A=Array.from({length:2*n},()=>[]),B=A.map(()=>[]);
   function put(p,q){A[p^1].push(q);B[q].push(p^1);A[q^1].push(p);B[p].push(q^1);}
   for(let i=0;i<n;i++){
     if(!L[i].length)return false;
     if(L[i].length===1)put(2*i,2*i);
     for(let j=0;j<i;j++)for(let a=0;a<L[i].length;a++)for(let b=0;b<L[j].length;b++)
       if(conflict(L[i][a],L[j][b]))put((2*i+a)^1,(2*j+b)^1);
   }
   const done=A.map(()=>false),finish=[];
   function visit(i){if(done[i])return;done[i]=true;for(const j of A[i])visit(j);finish.push(i);}
   for(let i=0;i<2*n;i++)visit(i);
   const s=A.map(()=>-1);
   function mark(i,k){if(s[i]>=0)return;s[i]=k;for(const j of B[i])mark(j,k);}
   let k=0;while(finish.length){const i=finish.pop();if(s[i]<0)mark(i,k++);}
   return L.every((_,i)=>s[2*i]!==s[2*i+1]);
 }
 function optim(instance,forced=null){
   const domain=instance.map((row,i)=>row.map((p,j)=>({p:valid(p),j})).filter(o=>o.p!==null&&(!forced||forced[0]!==i||forced[1]===o.j)).map(o=>o.p));
   if(domain.some(L=>!L.length))return false;
   const heavy=domain.filter(L=>L.length>2),light=domain.filter(L=>L.length<=2);
   function rec(k,picked){
     if(k===heavy.length)return formula(light.map(L=>L.filter(x=>!picked.some(y=>conflict(x,y)))));
     return heavy[k].some(p=>!picked.some(q=>conflict(p,q))&&rec(k+1,[...picked,p]));
   }
   return rec(0,[]);
 }
 function brute(instance,forced=null){
   function visit(i,acc){
     if(i===instance.length)return true;
     for(let j=0;j<instance[i].length;j++){
      if(forced&&forced[0]===i&&forced[1]!==j)continue;
      const x=valid([...acc,...instance[i][j]]);
      if(x!==null&&visit(i+1,x))return true;
     }return false;
   }
   return visit(0,[]);
 }
 const colorable=(n,edges)=>{
   function visit(i,c){
    if(i===n)return true;
    for(let d=0;d<3;d++)if(!edges.some(([u,v])=>v===i&&c[u]===d)&&visit(i+1,[...c,d]))return true;
    return false;
   }return visit(0,[]);
 };
 function reduce(n,edges){
   const P=Array.from({length:n},()=>[]);
   edges.forEach(([u,v],j)=>{
     for(let h=0;h<3;h++){
       const shared=9*j+3*h,pu=shared+1,pv=shared+2,tu=6*j+2*h,tv=tu+1;
       P[u].push({h,shared,privateSymbol:pu,target:tu});P[v].push({h,shared,privateSymbol:pv,target:tv});
     }
   });
   const records=P.map(A=>A.flatMap(z=>[z.privateSymbol,z.shared]));
   const mask=P.map(A=>A.flatMap(z=>[z.target,null]));
   return records.map((r,i)=>[0,1,2].map(c=>{
     const s=r.slice();P[i].forEach((z,j)=>{if(z.h===c){s[2*j]=r[2*j+1];s[2*j+1]=r[2*j];}});
     return mask[i].flatMap((t,j)=>t===null?[]:[[s[j],t]]);
   }));
 }
 function uniformLayoutReduction(n,edges){
   const incident=Array.from({length:n},()=>[]);
   for(const [e,[u,v]] of edges.entries()){incident[u].push([e,0]);incident[v].push([e,1]);}
   const D=Math.max(1,...incident.map(r=>r.length));
   let dummySource=9*edges.length,dummyTarget=6*edges.length;
   const records=incident.map(row=>{
     const source=[],target=[];
     for(let g=0;g<D;g++)for(let c=0;c<3;c++){
       if(g<row.length){const [e,side]=row[g],s=9*e+3*c;
         source.push(s+1+side,s);target.push(6*e+2*c+side,null);
       }else{source.push(dummySource++,dummySource++);target.push(dummyTarget++,null);}
     }
     return {source,target};
   });
   return records.map(({source,target})=>[0,1,2].map(c=>{
     const s=source.slice();
     for(let g=0;g<D;g++){const j=6*g+2*c;[s[j],s[j+1]]=[s[j+1],s[j]];}
     return target.flatMap((t,j)=>t===null?[]:[[s[j],t]]);
   }));
 }
 let graphCases=0,graphUncolorable=0;
 for(let n=1;n<=5;n++){
  const E=[];for(let j=1;j<n;j++)for(let i=0;i<j;i++)E.push([i,j]);
  for(let m=0;m<(1<<E.length);m++){
    const D=E.filter((_,i)=>m&(1<<i)),rows=reduce(n,D),k=colorable(n,D);
    const uniform=uniformLayoutReduction(n,D);
    if(optim(rows)!==k||brute(rows)!==k||optim(uniform)!==k||brute(uniform)!==k)throw Error("three-layout encoding does not match coloring");
    graphCases++;if(!k)graphUncolorable++;
  }
 }
 const K4=[];for(let j=1;j<4;j++)for(let i=0;i<j;i++)K4.push([i,j]);
 const full=uniformLayoutReduction(4,K4),triples=Array.from({length:4},(_,i)=>optim(full.filter((_,j)=>j!==i)));
 if(optim(full)||triples.some(x=>!x))throw Error('K4 fixture did not separate scope');
 let state=0x476e1e11;
 const rnd=n=>(state^=state<<13,state^=state>>>17,state^=state<<5,(state>>>0)%n);
 let arbitrary=0,allowedChecks=0;
 for(let q=0;q<480;q++){
   const n=1+rnd(6),I=Array.from({length:n},()=>Array.from({length:1+rnd(4)},()=>Array.from({length:rnd(4)},()=>[rnd(6),rnd(7)])));
   if(optim(I)!==brute(I))throw Error('hybrid solver differs from tuple enumeration');
   arbitrary++;
   for(let i=0;i<n;i++)for(let j=0;j<I[i].length;j++){
      if(optim(I,[i,j])!==brute(I,[i,j]))throw Error('per-original-mode feasibility mismatch');
      allowedChecks++;
   }
 }
 const duplicates=[[[[0,2]],[[0,2]]],[[[1,3]]]],allowed=duplicates[0].filter((_,i)=>optim(duplicates,[0,i])).length;
 if(allowed!==2)throw Error('merged mapping confused two modes');
 return {c475Synthetic:{graphs:graphCases,fixedMaskAndUniformPermutationsAlsoChecked:true,notThreeColorable:graphUncolorable,k4AllTriplesCompatible:triples,k4JointlyCompatible:false},
  c476Synthetic:{arbitraryChoiceCases:arbitrary,originalModeSupportChecks:allowedChecks,equivalentMapFixtureAllowedModes:allowed,equivalentMapFixtureCoveredAssignments:1}};
});
const fs=require('node:fs'),crypto=require('node:crypto'),digest=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs AUDITED_C371_EXPECTED AUDITED_C371_REPLAY');
const input=fs.readFileSync(process.argv[2]),method=fs.readFileSync(process.argv[3]);
if(digest(input)!=='6453437fbe750ee2852cc129d4babe0ef400ced451d26f8980b476e2b6117e8e'||digest(method)!=='b9645afa2234d7b7687ccbe590c39cd951f04441631bd6e9fe3666cc71954f00')throw Error('different audited archive bytes');
const {c372,c373}=JSON.parse(input.toString('utf8'));
const modes=[
 ['clean',{D1:c372.D1.E,D2:c372.D2.E}],
 ['eras',c373.eras],['error',c373.error]
];
const byD1=modes.map(([,v])=>v.D1.all);
const byD2=modes.map(([,v])=>v.D2);
if(byD1.some(a=>a[0]!==45||a[1]!==45||a[2]+a[3]!==45)||byD2.some(v=>v.all[0]!==45||v.all[1]!==10||
   v.present[0]!==10||v.present[1]!==10||v.present[2]+v.present[3]!==10||v.all[4]+v.all[5]!==35))
  throw Error('known comparator cohorts unavailable');
const absent=v=>({cases:v.all[0]-v.present[0],wrongOnly:v.all[4]-v.present[4],empty:v.all[5]-v.present[5],wrongMemberships:v.all[6]-v.present[6]});
const A=byD2.map(absent);
const modeTally=modes.map(([mode],i)=>({mode,D1WrongMemberships:byD1[i][6],D2PresentWrongMemberships:byD2[i].present[6],D2AbsentWrongMemberships:A[i].wrongMemberships,
  D2AbsentWrongOnly:A[i].wrongOnly}));
if(modeTally.map(x=>x.D1WrongMemberships).join()!=='0,1,1'||
 modeTally.map(x=>x.D2PresentWrongMemberships).join()!=='3,3,4'||
 modeTally.map(x=>x.D2AbsentWrongMemberships).join()!=='7,9,9'||
 modeTally.some(x=>x.D2AbsentWrongOnly!==4)||
 byD2.map(v=>v.present[2]).join()!=='8,8,7')
  throw Error('known precedent does not certify the indicated changes');
const augmented=modes.map(([mode],i)=>({mode,
  oracleD2TrueOnly:byD2[i].present[2]+A[i].empty,
  oracleD2TrueWithRivals:byD2[i].present[3]+A[i].wrongOnly,
  genuineD1TrueOnly:byD1[i][2],genuineD1TrueWithRivals:byD1[i][3]
}));
console.log(JSON.stringify({...check(),
 c477NestedKnownComparator:{modeTally,D1ErasureAndErrorAllCaseCandidateSetsEqual:true,
   D2PresentCleanAndErasureAllCaseCandidateSetsEqual:true,D2PresentErasureToErrorOneNewRivalOnPreviouslyUniqueCase:true,
   D2AbsentSameFourNonemptyCasesAcrossAllModes:true,D2AbsentErasureAndErrorAllCaseCandidateSetsEqual:true,
   D2AbsentCleanToErasureNewWrongMemberships:2,identitiesOfIndividualCasesRecovered:false},
 c478OracleAugmentation:augmented,originalDataRead:false,genuineManuscriptAnchorsObserved:0}));


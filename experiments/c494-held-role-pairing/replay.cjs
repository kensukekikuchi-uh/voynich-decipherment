'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs PRIOR_EXPECTED PRIOR_METHOD');
const a=fs.readFileSync(process.argv[2]), b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='5433cc5813243235b921e23b167a87fb8384ec06fc64e9c5d9265e8ae87c29b1'||sha(b)!=='f7710f4277f19df3605c5af07ec30589b36a2db1253fcb9ba288c1d104c0cf55')throw Error('wrong pinned C433–435 package');
const {c433,c434,c435}=JSON.parse(a.toString('utf8'));
function summary(s){return [s[2],s[1]-s[2]]}
function factors(table,P,S){
 const out=[];
 for(let a=0;a<=P[0];a++)for(let b=0;b<=P[1];b++)for(let c=0;c<=S[0];c++)for(let d=0;d<=S[1];d++){
   if(a*c===table[0]&&a*d===table[1]&&b*c===table[2]&&b*d===table[3])out.push([a,b,c,d]);
 }
 if(out.length!==1)throw Error('anonymous factors are not uniquely pinned');
 return out[0];
}
function distribution(v){
 const P=[...Array(v[0]).fill(1),...Array(v[1]).fill(0)],S=[...Array(v[2]).fill(1),...Array(v[3]).fill(0)];
 const turn=P.length>S.length,small=turn?S:P,big=turn?P:S,res={};
 function rec(i,used,A,B){
  if(i===small.length){const key=[A,B].join(',');res[key]=(res[key]||0)+1;return}
  for(let j=0;j<big.length;j++)if((used&(1<<j))===0){const p=turn?big[j]:small[i],s=turn?small[i]:big[j];rec(i+1,used|(1<<j),A+(p&&!s?1:0),B+(!p&&s?1:0));}
 }
 if(big.length>30)throw Error('fixed fixture too large for mask');rec(0,0,0,0);
 return {pairs:small.length,res};
}
function cross(A,B){
 const out={};
 for(const [p,v] of Object.entries(A))for(const [q,w] of Object.entries(B)){
   const [x,y]=p.split(',').map(Number),[u,z]=q.split(',').map(Number),key=[x+u,y+z].join(',');
   out[key]=(out[key]||0)+v*w;
 }
 return out;
}
const C494={},C495={},C496={};
const r1=c434.panels.f68r1;
const sym=s=>({firstAtStart:s.firstSymbolInitialTypes,firstInternal:s.firstSymbolNoninitialTypes,firstAny:s.firstSymbolPresentTypes,
 initialAndInternal:s.firstSymbolInitialTypes+s.firstSymbolNoninitialTypes-s.firstSymbolPresentTypes,
 cueAtStart:s.typesByLocation[0]});
for(const mode of ['strict','bang']){
 C494[mode]={};C495[mode]={};
 for(const [kind,p,s] of [['H','PH','SH'],['consensus','PHF','SHV']]){
   const z=c435[mode][kind],P=r1[mode][p].novel,S=r1[mode][s].novel;
   if(z.distinctP!==P.types||z.distinctS!==S.types||z.sharedTypesExcluded!==1||
       z.eligiblePWithCue!==P.anyLinearTypes||z.eligibleSWithCue!==S.anyLinearTypes)throw Error('source cohort or shared form');
   let res={'0,0':1}, maximumDisjointPairs=0, strata={};
   for(const [l,tab] of Object.entries(z.byLength)){
     const v=factors(tab,summary(P.byLength[l]),summary(S.byLength[l])),D=distribution(v);
     res=cross(res,D.res);maximumDisjointPairs+=D.pairs;strata[l]=v;
   }
   C494[mode][kind]={strata,maximumDisjointPairs,maximumMatchingCount:Object.values(res).reduce((u,v)=>u+v,0),pOnlyAndSOnlyCountsAcrossMatchings:res};
   const x=sym(P),y=sym(S);
   C495[mode][kind]={P:x,S:y,initialCompleteCueAmongInitialFirstSymbol:{P:[x.cueAtStart,x.firstAtStart],S:[y.cueAtStart,y.firstAtStart]}};
 }
}
const proof=C495.strict.consensus;
if(proof.P.initialAndInternal!==0||proof.S.firstAtStart!==1||proof.S.initialAndInternal!==1)throw Error('shared first-character exclusion cannot be shown');
for(const key of ['f68r1','f68r2']){C496[key]={};for(const mode of ['strict','bang']){
  const {B1,B2,editorialCuts}=c433[key].arms[mode], [p1,f1]=B1,[p2,f2]=B2;
  if(p2>p1||f2!==f1)throw Error('nested finite case changed');
  C496[key][mode]={editorialCuts,B1,B2,lostTruePredictions:p1-p2,lostFalsePredictions:f1-f2,precision:[ [p1,p1+f1], [p2,p2+f2] ], identicalPredictionSet:p1===p2};
}}
function deleteOne(strata){
 const v=Object.values(strata),profile={};
 for(const [j,row] of v.entries())for(let k=0;k<4;k++)if(row[k]){
   const w=v.map(a=>a.slice());w[j][k]--;
   const a=w.map(distribution);let outcomes={'0,0':1},pairs=0;
   for(const d of a){outcomes=cross(outcomes,d.res);pairs+=d.pairs}
   const delta=Object.keys(outcomes).map(q=>{const [x,y]=q.split(',').map(Number);return x-y});
   const key=[pairs,Math.min(...delta),Math.max(...delta)].join(',');
   profile[key]=(profile[key]||0)+row[k];
 }
 return {keyOrder:['maximumPairs','minPOnlyMinusSOnly','maxPOnlyMinusSOnly'],typeOmissionCounts:profile};
}
const C497=Object.fromEntries(Object.entries(C494).map(([mode,arms])=>[mode,Object.fromEntries(Object.entries(arms).map(([k,r])=>[k,deleteOne(r.strata)]))]));
console.log(JSON.stringify({C494,C495,C496,C497,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

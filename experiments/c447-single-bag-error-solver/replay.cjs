'use strict';
// Counts and statuses only; no inferred assignment is exposed by this interface.
const decodeOneBadBag=(function decodeOneBadBag(S,Y){
 const isRows=x=>Array.isArray(x)&&x.length>1&&Array.isArray(x[0])&&x[0].length>0&&Array.from(x).every(row=>Array.isArray(row)&&row.length===x[0].length&&Array.from(row).every(v=>Number.isSafeInteger(v)&&v>=0));
 if(!isRows(S)||!Array.isArray(Y)||S.length!==Y.length) return {status:"invalid-input",candidates:null,examined:0};
 if(Array.from(Y).some(row=>row===null||row===undefined)) return {status:"unobserved",candidates:null,examined:0};
 if(!isRows(Y)||S[0].length>Y[0].length) return {status:"invalid-input",candidates:null,examined:0};
 const Q=S.length,M=S[0].length,N=Y[0].length;
 const t=x=>Array.from({length:x[0].length},(_,j)=>x.map(row=>row[j]));
 const source=t(S),target=t(Y),keys=new Set;
 const vec=(v,omit)=>v.filter((_,i)=>i!==omit);
 const signature=v=>v.join(",");
 const profiles=new Map;
 for(let omit=-1;omit<Q;omit++){
  const T=new Map;
  for(let i=0;i<M;i++){
   const x=vec(source[i],omit),k=signature(x);
   if(!x.some(a=>a>0)||T.has(k))return {status:"precondition-not-met",candidates:null,examined:0};
   T.set(k,i);
  }
  profiles.set(omit,T);
 }
 let verified=0;
 for(const [omit,T] of profiles){
  const map=Array(M).fill(-1);let good=true;
  for(let p=0;p<N;p++){
   const x=vec(target[p],omit);if(!x.some(a=>a>0))continue;
   const i=T.get(signature(x));
   if(i===undefined||map[i]!==-1){good=false;break;}
   map[i]=p;
  }
  if(!good||map.includes(-1))continue;
  const inv=Array(N).fill(-1);map.forEach((x,i)=>inv[x]=i);
  let errs=0;verified++;
  for(let q=0;q<Q&&errs<=1;q++){
   for(let j=0;j<N;j++){
    const targetExpected=inv[j]===-1?0:S[q][inv[j]];
    if(Y[q][j]!==targetExpected){errs++;break;}
   }
  }
  if(errs<=1)keys.add(map.join(","));
 }
 const candidates=keys.size;
 return {status:candidates===0?"incompatible":candidates===1?"unique":"ambiguous",candidates,examined:profiles.size};
});
module.exports={decodeOneBadBag};

if(require.main===module){
 let state=0x447bda29;
 const rnd=n=>(state^=state<<13,state^=state>>>17,state^=state<<5,(state>>>0)%n);
 function keys(m,n){
   const out=[];
   function rec(k,used){if(k.length===m){out.push(k);return;}for(let j=0;j<n;j++)if(!(used&(1<<j)))rec([...k,j],used|(1<<j));}
   rec([],0);return out;
 }
 function answer(S,key,n){return S.map(r=>{const z=Array(n).fill(0);key.forEach((j,i)=>z[j]=r[i]);return z;});}
 function reference(S,Y,K,n){
   let hits=0;
   for(const k of K){
     const P=answer(S,k,n);let discrep=0;
     for(let q=0;q<S.length;q++)if(P[q].some((x,j)=>x!==Y[q][j])&&++discrep>1)break;
     hits+=+(discrep<=1);
   }
   return hits;
 }
 const z={cases:0,eligible:0,precondition:0,unique:0,ambiguous:0,incompatible:0,bruteAssignments:0};
 function check(S,Y){
   const a=decodeOneBadBag(S,Y);z.cases++;
   if(a.status==='precondition-not-met'){z.precondition++;return null;}
   const K=keys(S[0].length,Y[0].length);
   if(reference(S,Y,K,Y[0].length)!==a.candidates)throw Error('brute force count differs');
   z.bruteAssignments+=K.length;z.eligible++;z[a.status]++;return a.candidates;
 }
 for(let q=0;q<1000;q++){
   const m=2+rnd(4),n=m+1,N=2+rnd(7);
   const S=Array.from({length:N},()=>Array.from({length:m},()=>rnd(3))),K=keys(m,n);
   const y=answer(S,K[rnd(K.length)],n);
   for(let i=0,Nerr=rnd(4);i<Nerr;++i)y[rnd(N)][rnd(n)]+=1+rnd(2);
   check(S,y);
 }
 const S=[[1,2,3,4],[1,2,3,4],[1,1,3,3],[1,1,3,3]],K=[0,1,2,3],G=[1,0,2,3],t=answer(S,K,5),p=answer(S,G,5);
 if(check(S,[p[0],...t.slice(1)])!==2)throw Error('two-key fixture');
 const Z=[[1,2,2,1],[1,2,1,2],[1,1,2,2],[1,1,1,1],[1,1,1,1]],truth=answer(Z,K,5);
 if(check(Z,[[2,1,1,2,0],...truth.slice(1)])!==3)throw Error('outside two-close-pair premise fixture');
 const large=Array.from({length:27},(_,q)=>Array.from({length:11},(_,j)=>q<=1?j+1:q===2?j+2:(j*7+q*3+j*q)%9));
 const sampleMap=Array.from({length:11},(_,j)=>(5*j+3)%26);
 const received=answer(large,sampleMap,26);received[4][0]+=3;
 const tested=decodeOneBadBag(large,received);
 if(tested.candidates!==1||tested.examined!==28)throw Error('27-question synthetic fixture');
 const validation={
   unobserved:decodeOneBadBag(S,[null,...t.slice(1)]).status,
   malformed:decodeOneBadBag(S,[{},...t.slice(1)]).status,
   sparse:decodeOneBadBag([[1,0],[1,1]],[[1,,0],[0,1,1]]).status,
   nonseparating:decodeOneBadBag([[1,0],[1,1]],[[1,0,0],[0,1,1]]).status
 };
 if(validation.unobserved!=='unobserved'||validation.malformed!=='invalid-input'||validation.sparse!=='invalid-input'||validation.nonseparating!=='precondition-not-met')throw Error('invalid-input cases');
 console.log(JSON.stringify({c447:{syntheticBruteForce:z,fullSizeSynthetic:tested,inputStatuses:validation,
   manuscriptDataRead:false,independentlyKnownExtraBags:0}}));
}

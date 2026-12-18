'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('pass pinned older conditional anchor result');
const bytes=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(bytes).digest('hex')!=='0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866')throw Error('wrong anchor archive bytes');
function run(previous){
if(previous.c402.active!==11||previous.c402.groups!==8||previous.c402.nontrivialGroups.join()!=='2,3'||previous.c402.conditionalKeys!=='12')throw Error('wrong archive scope');
const ids=n=>Array.from({length:n},(_,i)=>i);
function* combos(I,j=I.length,loc=0,p=[]){
 if(!j){yield p;return}
 for(let i=loc;i<=I.length-j;i++)yield* combos(I,j-1,i+1,[...p,I[i]]);
}
const proj=(X,U)=>X.map(v=>U.map(i=>v[i]).join(',')).sort().join('|');
const ok=(X,Y,U)=>proj(X,U)===proj(Y,U);
const count=(X,i)=>X.reduce((n,w)=>n+w[i],0);
function obs(X,Y,U){
 if(ok(X,Y,U))return null;
 U=[...U];
 for(const j of [...U]){
  const v=U.filter(q=>q!==j);if(!ok(X,Y,v))U=v;
 }
 return U;
}
function clipped(X,Y,U,s,min){
 if(U.length<min)return false;
 const e=obs(X,Y,U);
 if(!e)return true;
 if(e.length>4)throw Error('overwidth');
 return s>0&&e.some(i=>clipped(X,Y,U.filter(x=>i!==x),s-1,min));
}
function parity(dim,k){
 const A=[],B=[];
 for(let p=0;p<1<<dim;p++){
  const v=ids(k).map(i=>i<dim?1+((p>>i)&1):1);
  (v.reduce((a,b)=>a+b,0)%2?A:B).push(v);
 }
 return [A,B];
}
let seed=16892421;const rand=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>16)%n;
const rows=(c,n)=>ids(c).map(()=>ids(n).map(()=>rand(3)));
const perm=(u)=>{const a=[...u];for(let i=a.length-1;i>0;i--){const j=rand(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;};
let abstractFixtures=0,subsetsCompared=0,budgetChecks=0,fullFits=0,floorRejects=0;
function verifyDeletion(X,Y,U){
 const bad=[];
 for(let r=1;r<=Math.min(4,U.length);r++)for(const e of combos(U,r))if(!ok(X,Y,e))bad.push(e);
 const rank=new Map();
 for(let r=0;r<=U.length;r++)for(const D of combos(U,r)){
  const K=U.filter(x=>!D.includes(x)), a=ok(X,Y,K), b=bad.every(e=>e.some(x=>D.includes(x)));
  if(a!==b)throw Error('witness equivalence');
  subsetsCompared++;
  if(a){rank.set(K.length,true);if(!r)fullFits++;}
 }
 for(let s=0;s<=U.length;s++)for(const min of new Set([0,1,Math.ceil(U.length/2),U.length])){
  const ex=ids(U.length+1).some(k=>k>=min&&k>=U.length-s&&rank.get(k));
  const val=clipped(X,Y,U,s,min);if(val!==ex)throw Error('branch or floor');
  if(!val&&min&&clipped(X,Y,U,s,0))floorRejects++;
  budgetChecks++;
 }
 abstractFixtures++;
}
for(let z=0;z<128;z++){
 const k=2+rand(6),c=1+rand(11),X=rows(c,k),Y=perm(X.map(v=>[...v]));
 if(z%4)for(let j=0;j<1+(z%3);j++) Y[rand(c)][rand(k)]=rand(3);
 verifyDeletion(X,Y,ids(k));
}
for(let d=2;d<=4;d++){
 const [X,Y]=parity(d,6);verifyDeletion(X,Y,ids(6));
 if(obs(X,Y,ids(6)).length!==d)throw Error('sharp edge');
}
// Fixed complete target alphabet; seek best admissible one-sided whole-slot replacement.
function* injections(a,q,p=[]){
 if(p.length===a){yield p;return}
 for(const j of ids(q))if(!p.includes(j))yield* injections(a,q,[...p,j]);
}
function minrepair(X,Y,U,preserve){
 if(preserve&&U.some(i=>count(X,i)!==count(Y,i)))return null;
 let best=null;
 for(const f of injections(X.length,Y.length)){
  let n=0;
  for(const j of U){
   if(Y.some((v,i)=>v[j]!== (f.includes(i)?X[f.indexOf(i)][j]:0)))n++;
  }
  if(best===null||n<best)best=n;
 }
 return best;
}
function minremove(X,Y,U){
 const m=Math.max(X.length,Y.length);
 const Xp=[...X,...rowsZero(m-X.length,U.length)],Yp=[...Y,...rowsZero(m-Y.length,U.length)];
 for(let d=0;d<=U.length;d++) for(const K of combos(U,U.length-d))if(ok(Xp,Yp,K))return d;
 throw Error('empty retains equality');
}
const rowsZero=(c,k)=>ids(c).map(()=>ids(k).map(()=>0));
let repairFixtures=0, alphabetTooSmall=0, lengthBlocked=0, sameLength=0;
for(let z=0;z<256;z++){
 const k=1+rand(5),q=1+rand(4),left=1+rand(4),X=rows(left,k).filter(v=>v.some(x=>x)),Y=rows(q,k),U=ids(k);
 if(z%4===0&&left===q)for(const i of ids(left))X[i]&& (Y[i]=[...X[i]]);
 const d=minremove(X,Y,U),a=minrepair(X,Y,U,false),b=minrepair(X,Y,U,true), lengths=U.every(i=>count(X,i)===count(Y,i));
 if(a!==(X.length<=q?d:null)||b!==(X.length<=q&&lengths?d:null))throw Error('corruption equivalence');
 if(X.length>q)alphabetTooSmall++;
 if(X.length<=q&&!lengths)lengthBlocked++;
 if(X.length<=q&&lengths)sameLength++;
 repairFixtures++;
}
function group(X,A){
 const h=new Map();
 for(const x of X){const key=A.map(i=>x[i]).join(',');if(!h.has(key))h.set(key,[]);h.get(key).push(x);}
 return h;
}
function classwise(X,Y,A,U){
 const H=group(X,A),J=group(Y,A);
 if(H.size!==J.size)return false;
 for(const [a,G] of H){
  const V=J.get(a);if(!V||V.length!==G.length)return false;
  const r=Math.min(U.length,Math.floor(Math.log2(G.length))+1);
  if([...combos(U,r)].some(T=>!ok(G,V,T)))return false;
 }
 return true;
}
// Single-column multisets must already match. Then choose pairs based only on X.
function C3(X,Y,U){
 if(U.some(i=>!ok(X,Y,[i])))return {match:false,pairs:0,branch:'singleMismatch'};
 const kind=j=>new Set(X.map(v=>v[j])).size;
 const varied=U.filter(j=>kind(j)>1), hub=varied.find(j=>kind(j)===X.length);
 if(hub!==undefined){
  const p=varied.filter(j=>j!==hub).map(j=>[j,hub]);
  return {match:p.every(T=>ok(X,Y,T)),pairs:p.length,branch:'hub'};
 }
 if(!varied.length)return {match:true,pairs:0,branch:'constant'};
 if(X.length!==3)throw Error('unexpected branch');
 const sg=j=>X.findIndex(x=>X.filter(y=>x[j]===y[j]).length===1);
 const representatives=new Map(),p=[];
 for(const j of varied){
  const key=sg(j);
  if(representatives.has(key))p.push([j,representatives.get(key)]);
  else representatives.set(key,j);
 }
 p.push(...combos([...representatives.values()],2));
 return {match:p.every(T=>ok(X,Y,T)),pairs:p.length,branch:'threeBinary'};
}
let sparse=0, anchorChecks=0, twoRequired=0, fewerThanAll=0, largestPairCount=0;
const bCount={};
for(let z=0;z<700;z++){
 const c=1+rand(3),k=2+rand(14),U=ids(k),X=rows(c,k);
 let Y=perm(X.map(v=>[...v]));
 if(z%4!==0){
  Y=X.map(v=>[...v]);
  for(let j=1;j<k;j++){const p=perm(ids(c)); for(const m of ids(c))Y[m][j]=X[p[m]][j];}
  if(z%8===1)Y[0][0]+=1;
 }
 const O=C3(X,Y,U);
 const pairedFull=ok(X,Y,U);
 if(O.match!==pairedFull||O.pairs>U.length)throw Error('sparse check');
 bCount[O.branch]=(bCount[O.branch]||0)+1;
 if(!pairedFull&&U.every(j=>ok(X,Y,[j])))twoRequired++;
 if(O.pairs<U.length*(U.length-1)/2)fewerThanAll++;
 largestPairCount=Math.max(largestPairCount,O.pairs);sparse++;
}
for(let z=0;z<256;z++){
 const k=2+rand(8),a=1+rand(k),c=1+rand(11),X=rows(c,k),Y=perm(X.map(v=>[...v])),U=ids(k);
 if(z%7)Y[rand(c)][rand(k)]+=1;
 if(ok(X,Y,U)!==classwise(X,Y,U.slice(0,a),U.slice(a)))throw Error('class partition');
 anchorChecks++;
}
const C693={slotErasure:'hit every originally nonmatching nonempty subset of size 1 to 4, for alphabet cap 11',branchLeavesAtMost:'4^s',requiresExactFixedRetainedSlots:true,synthetic:{abstractFixtures,subsetsCompared,budgetChecks,fullFits,floorRejects}};
const C694={indexBudget:'union of positions altered on either side',unrestrictedOneSideRepairRequires:'target palette admits injection from all fixed-side active symbols; each changed slot may take any bag',retainingObservedLengthAlsoRequires:'the two observed lengths agree at each slot',usesAnyCompatibleRetainedInjectionExtension:true,synthetic:{repairFixtures,alphabetTooSmall,lengthBlocked,sameLength}};
const C695={perAnchorProfileClassExtraSubsetSize:'min(number of extra slots, floor(log2(class size))+1)',conditionalArchivedAnchorClasses:previous.c402.nontrivialGroups,conditionalArchivedSingletonClasses:previous.c402.groups-previous.c402.nontrivialGroups.length,maximumAdditionalWordsInWitness:2,conditionalAnchoredExtraSlotErasure:'forced singleton deletions and vertex cover; other anchors cannot be erased',sparseThreeSymbolVerification:{singleSlotChecks:'all',extraPairChecksAtMost:'number of nonconstant extra columns',testAllDistinctHubOrSingletonRepresentatives:true,synthetic:{sparse,anchorChecks,twoRequired,fewerThanAll,largestPairCount,branches:bCount}}};
return {C693,C694,C695,actualWordBagsOrRepairsObserved:0,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(JSON.parse(bytes.toString('utf8')))));

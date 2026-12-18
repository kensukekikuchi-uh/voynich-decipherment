'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs AUDITED_C404_EXPECTED AUDITED_C404_REPLAY');
const raw=fs.readFileSync(process.argv[2]),method=fs.readFileSync(process.argv[3]);
if(sha(raw)!=='0313da394f5e710119ec7fa424cc8862ed1e457cece94e31c69d9ae7e95b054e'||
   sha(method)!=='e5eb9587599d57d027332485c78233728d63f141f1e5ad0f9b1e10bf065d7260')
  throw Error('different prior aggregate or audited method');
const {c404,c406,c407}=JSON.parse(raw.toString('utf8'));
const c2=x=>x<2?0:x*(x-1)/2,W=[61,80,96,115],q=W.map(k=>k-c407[k].exactOnly-c407[k].both);
if(c406.exactPairs!==1||W.some(k=>c407[k].exactOnly+c407[k].both<1)||new Set(q).size!==1)
 throw Error('single known repeat gap premise');
const gap=q[0],out={strict:{},bang:{}};
for(const side of ['H','V']){
 const sameSlots=c404.branches.strict.edition[side].slotOpportunities===c404.branches.bang.edition[side].slotOpportunities;
 if(!sameSlots)throw Error('branch frames differ');
 for(const tag of ['strict','bang']){
   const r=c404.branches[tag].edition[side],B=r.strata.sameDisjoint.all,U=r.unreadableWindows;
   if(r.slotOpportunities!==r.windows+U)throw Error('partition of candidate start slots invalid');
   let a=0;while(a<r.windows&&c2(a-2)<=B)a++;
   if(a===0||U+a>=2*gap+1||2*gap-(U+a-1)<4||gap-a<0)throw Error('outside matching/cross-pair proof regime');
   let active=0,plain=0,tight=0;
   const m=Math.floor(a/2);
   for(let f=1;f*(gap+1-a)<=U;f++){
     active=f;
     const p=Math.min(f*m,U-f*(gap-a));
     plain=Math.max(plain,p);
     for(let v=f;v<=p;v++){
       const g=Math.floor(v/f),h=v-g*f;
       const minSquareSum=(f-h)*g*g+h*(g+1)*(g+1);
       if(minSquareSum<=B)tight=Math.max(tight,v);
     }
   }
   out[tag][side]={unobservedStarts:U,eligibleStartsPerFragmentCeiling:a,sameNumberDisjointPairBudget:B,
       qualifyingFragmentCountCeiling:active,branchWindowGapCeiling:U+a-1,
       branchPairCountCeilingBeforeDisjointBudget:plain,branchPairCountCeiling:tight};
 }
 for(const tag of ['strict','bang']){
   const r=out[tag][side];
   r.gapCeilingUsingBranchInclusion=Math.min(r.branchWindowGapCeiling,out.bang[side].branchWindowGapCeiling);
   r.fixedGapPairsCeilingUsingBranchInclusion=Math.min(r.branchPairCountCeiling,out.bang[side].branchPairCountCeiling);
 }
}

function counts(records,allow){
 const W=[];let candidates=0;
 records.forEach((fragments,row)=>fragments.forEach((cells,fragment)=>{
  for(let j=0;j+3<cells.length;j++){
   candidates++;
   const span=cells.slice(j,j+4).map(t=>{
    if(!allow)return /^[a-z]+$/.test(t)?t:null;
    return /^[a-z!]+$/.test(t)&&/[a-z]/.test(t)?t.replace(/!/g,''):null;
   });
   if(span.every(Boolean))W.push({row,fragment,j,span});
  }
 }));
 const p={sameOverlap:[0,0,0],sameDisjoint:[0,0,0],near:[0,0,0],far:[0,0,0]};
 for(let i=0;i<W.length;i++)for(let j=i+1;j<W.length;j++){
   const a=W[i],b=W[j];
   const k=a.row===b.row?(a.fragment===b.fragment&&Math.abs(a.j-b.j)<4?'sameOverlap':'sameDisjoint'):Math.abs(a.row-b.row)<=3?'near':'far';
   const e=a.span.reduce((n,x,t)=>n+Number(x!==b.span[t]),0);
   p[k][0]++;p[k][1]+=+(e===0);p[k][2]+=+(e===1);
 }
 return {candidates,admitted:W.length,pairs:p};
}
function chapterGroups(chapters,widths){
 const out={};
 for(const k of widths){let total=0,exact=0,variant=0;
  for(const seq of chapters)for(let s=0;s+k+3<=seq.length;s++){
    total++;let a=false,b=false;
    for(let i=s;i<s+k;i++)for(let j=i+4;j<s+k;j++){
      let edits=0;for(let z=0;z<4;z++)edits+=+(seq[i+z]!==seq[j+z]);
      a=a||edits===0;b=b||edits===1;
    }
    exact+=+a;variant+=+b;
  }
  out[k]={total,exact,variant};
 }
 return out;
}
const flip=v=>[...v].reverse().map(w=>[...w].reverse().join(''));
const records=[
 [['abe','boo','cot','dot','abe','boo','cot','dot','edge','abe','boo','cot','not','bad?'],
  ['boa','jar!','fig','pea','tea','edge','boa','jar','fig','pea']],
 [['abe','boo','cot','dot','ink','tea','bee','loo','not']],
 [],
 [],
 [['abe','boo','cot','not','ink','tea','bee','loo','not','far']]
];
const chapters=[['ink','ac','be','ef','jar','ac','be','ef','jar','ac','be','ef','fig','pea'],
 ['tab','cob','oil','pot','hay','tab','cob','oil','pot','tea','tab','cob','oil','vat','oak','fir']];
const assert=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('artificial reflection invariant failed');};
const forward={strict:counts(records,false),bang:counts(records,true),chapterGroups:chapterGroups(chapters,[5,7,9])};
const reverseRecords=records.map(row=>row.map(flip)),reverseChapters=chapters.map(flip);
assert(forward.strict,counts(reverseRecords,false));assert(forward.bang,counts(reverseRecords,true));
assert(forward.chapterGroups,chapterGroups(reverseChapters,[5,7,9]));
if(forward.bang.pairs.sameDisjoint[1]<1||forward.bang.pairs.sameDisjoint[2]<1||
   forward.chapterGroups[9].exact<1||forward.chapterGroups[9].variant<1)
 throw Error('reflection fixture must really exercise positive repeats and variants');
// C404-style ordered variant-key count is not one of the statistics claimed invariant.
function sameDisjointOrderedKeys(records){
 const W=[];
 records[0].forEach((cells,fragment)=>{
   for(let j=0;j+3<cells.length;j++){
     const a=cells.slice(j,j+4);
     if(a.every(w=>/^[a-z]+$/.test(w)))W.push({fragment,j,a});
   }
 });
 let pairs=0;const types=new Set();
 for(let i=0;i<W.length;i++)for(let j=i+1;j<W.length;j++){
   const l=W[i],r=W[j];
   if(l.fragment===r.fragment&&Math.abs(l.j-r.j)<4)continue;
   const delta=[];l.a.forEach((w,z)=>{if(w!==r.a[z])delta.push(z);});
   if(delta.length===1){pairs++;types.add(JSON.stringify([0,0,delta[0],l.a,r.a]));}
 }
 return {pairs,orderedTypeKeys:types.size};
}
const counterexample=[[['ant','bee','cat','dog','?','ant','bee','cat','eel'],['ant','bee','cat','eel']]];
const cf=sameDisjointOrderedKeys(counterexample),cr=sameDisjointOrderedKeys(counterexample.map(row=>row.map(flip)));
assert(cf,{pairs:2,orderedTypeKeys:1});assert(cr,{pairs:2,orderedTypeKeys:2});
const verifyScores=(function verifyScores(){
 const V=['a','b','c','u','#'];
 function tables(records,k,ends){
   const trans=new Map, pred=new Map;
   for(const tokens of records){
      const q=tokens.map(t=>V.includes(t)?t:'u');
      const pad=Array(k).fill('#'),x=ends?[...pad,...q,...pad]:q;
      for(let j=0;j+k<x.length;j++){
       const t=x.slice(j,j+k+1).join(''),u=t.slice(0,k);
       trans.set(t,(trans.get(t)??0)+1);pred.set(u,(pred.get(u)??0)+1);
      }
   }
   return {trans,pred};
 }
 function gcd(x,y){return y?gcd(y,x%y):x;}
 function likelihood(train,test,k,ends,p){
   const a=tables(train,k,ends),b=tables(test,k,ends),[n,d]=p;
   let x=1n,y=1n;
   for(const [t,f] of b.trans){
      const hist=t.slice(0,k);
      x*=(BigInt(a.trans.get(t)??0)*d+n)**BigInt(f);
      y*=(BigInt(a.pred.get(hist)??0)*d+n*BigInt(V.length))**BigInt(f);
      const q=gcd(x,y);x/=q;y/=q;
   }
   return [x.toString(),y.toString()];
 }
 const reverse=xs=>xs.map(s=>[...s].reverse());
 let seed=0x463f84;
 const rand=n=>(seed^=seed<<13,seed^=seed>>>17,seed^=seed<<5,(seed>>>0)%n);
 const recordset=()=>Array.from({length:1+rand(7)},()=>Array.from({length:rand(12)},()=>"abc?"[rand(4)]));
 let cases=0,recordsChecked=0,renamingChecks=0;
 const P={a:'b',b:'c',c:'a',u:'u','#':'#'};
 const rename=xs=>xs.map(s=>s.map(t=>P[t]??t));
 const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1];
 for(let i=0;i<220;i++){
   const L=recordset(),R=recordset();
   for(const k of [1,2,3,5])for(const p of [[1n,1n],[1n,2n],[3n,2n]]){
     const a=likelihood(L,R,k,true,p),b=likelihood(reverse(L),reverse(R),k,true,p);
     if(!eq(a,b))throw Error('exact likelihood symmetry violated');
     cases++;
     for(const seq of R){
       if(!eq(likelihood(L,[seq],k,true,p),likelihood(reverse(L),reverse([seq]),k,true,p)))
         throw Error('per-record padded symmetry violated');
       recordsChecked++;
     }
     for(const closed of [false,true]){
       if(!eq(likelihood(L,R,k,closed,p),likelihood(rename(L),rename(R),k,closed,p)))throw Error('simultaneous renaming failed');
       renamingChecks++;
     }
   }
 }
 const tr=[['a','a','b']],te=[['a','b']];
 const f=likelihood(tr,te,1,false,[1n,1n]),r=likelihood(reverse(tr),reverse(te),1,false,[1n,1n]),fixed=likelihood(tr,rename(te),1,false,[1n,1n]);
 if(f.join()!=="2,7"||r.join()!=="1,3"||fixed.join()!=="1,5")throw Error('asymmetric comparator mismatch');
 return {artificialCorpora:220,exactMatchedBookendChecks:cases,perHeldRecordBookendChecks:recordsChecked,
   exactSimultaneousRelabelChecks:renamingChecks,alpha:["1","1/2","3/2"],contextLengths:[1,2,3,5],
   openBoundaryCounterexample:{forward:f,backward:r},fixedTrainingRelabeledTestCounterexample:{unaltered:f,relabeled:fixed}};
});
console.log(JSON.stringify({c461:{knownReferenceGap:gap,artifactBounds:out},
 c462Synthetic:{sameCensusAfterReflection:true,forward,orderedTypeKeyCounterexample:{forward:cf,reversed:cr}},
 c463C464Synthetic:verifyScores(),originalHistoricalDataRead:false,readingDirectionInferred:false}));

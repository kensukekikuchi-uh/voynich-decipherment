'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs AUDITED_C410_EXPECTED_JSONL');
const bytes=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(bytes).digest('hex')!=='7ba22323f61cb7269e7db373c572e1212ccc5528f1b8bd4583c739979ac883eb')
 throw Error('different C410 audited aggregate');
const {c412}=JSON.parse(bytes.toString('utf8'));
if(c412.activeLetters!==11||c412.pairCount!==55)throw Error('outside C445 assumptions');
function coverageForSymbolGuarantee(S,discarded){
 const p=Math.min(...S.presenceSupport),diff=S.differenceSupport;
 if(S.presenceSupport.length!==c412.activeLetters||diff.length!==c412.pairCount||p<=discarded)
   throw Error('unassessed unexposed source symbols');
 const e=diff.filter(n=>n<=discarded).length;
 let leastVertices=0;
 while(leastVertices*(leastVertices-1)/2<e)leastVertices++;
 const mostVertices=Math.min(c412.activeLetters,2*e);
 return {presenceMinimum:p,closePairs:e,admissibleAnswerDisagreementCoordinates:discarded,
   sizesOfFixedAlwaysIdentifiableSymbolSetMin:c412.activeLetters-mostVertices,
   sizesOfFixedAlwaysIdentifiableSymbolSetMax:c412.activeLetters-leastVertices};
}
const oneKnownErasure=Object.fromEntries(['P','f75','all'].map(k=>[k,coverageForSymbolGuarantee(c412[k],1)]));
const fullUnionOneUnknownError=coverageForSymbolGuarantee(c412.all,2);
if(fullUnionOneUnknownError.presenceMinimum!==5||fullUnionOneUnknownError.closePairs!==2||Math.min(...c412.all.differenceSupport)!==2||c412.all.fullyExposed!==27)
  throw Error('outside C446 two-close-pair distance-two assumptions');
const synth=(function tests(){
 const specs=[
  {kind:"shared-close-pairs",columns:[[1,1,1,1],[2,2,1,1],[1,1,2,2],[3,3,3,3]],target:5},
  {kind:"disjoint-same-support",columns:[[1,1,1,1],[2,2,1,1],[3,3,3,3],[4,4,3,3]],target:5},
  {kind:"disjoint-overlapping-support",columns:[[1,1,1,1,1],[2,2,1,1,1],[3,3,3,3,3],[4,3,4,3,3]],target:5},
  {kind:"six-edges-counterexample",columns:[[1,1,1,1,1],[2,2,1,1,1],[2,1,2,1,1],[1,2,2,1,1]],target:5}
 ];
 function synth(s){
   const C=s.columns,m=C.length,d=C[0].length,W=s.target,profiles=[];
   function add(prefix,mask){
     if(prefix.length===m){profiles.push(prefix);return;}
     for(let x=0;x<W;x++)if(!(mask&(1<<x)))add([...prefix,x],mask|(1<<x));
   }add([],0);
   const response=key=>Array.from({length:d},(_,j)=>{const z=Array(W).fill(0);key.forEach((x,h)=>z[x]=C[h][j]);return z.join(".");});
   const code=profiles.map(response),obsKeys=new Map;
   const V=Array.from({length:d},(_,j)=>[...new Set([...code.map(x=>x[j]),"!outside!"])]);
   function up(a,j){const word=a.join("|"),ret=obsKeys.get(word);if(ret)ret.push(j);else obsKeys.set(word,[j]);}
   code.forEach((c,i)=>{up(c,i);for(let j=0;j<d;++j)for(const b of V[j])if(b!==c[j]){const p=[...c];p[j]=b;up(p,i);}});
   const deg=Array(m).fill(0);
   let close=0;for(let i=1;i<m;i++)for(let j=0;j<i;j++){
     const difference=C[i].reduce((z,x,k)=>z+Number(x!==C[j][k]),0);
     if(difference<=2){++close;++deg[i];++deg[j];}
   }
   let max=0;const possibleAmbiguous=new Set;
   for(const indices of obsKeys.values()){
      max=Math.max(max,indices.length);
      const p=profiles[indices[0]];
      for(const q of indices.slice(1))profiles[q].forEach((x,i)=>{if(x!==p[i])possibleAmbiguous.add(i)});
   }
   if((s.kind==='six-edges-counterexample'?(close!==6||max<3):(close!==2||max!==2))||possibleAmbiguous.size!==deg.filter(d=>d>0).length)throw Error('toy profile/distance invariant');
   return {kind:s.kind,keys:profiles.length,questions:d,distinctObservedReports:obsKeys.size,closePairs:close,maximumKeysInList:max,everAmbiguousSymbols:possibleAmbiguous.size,alwaysIdentifiableSymbols:m-possibleAmbiguous.size};
 }
 return specs.map(synth);
});
console.log(JSON.stringify({c445AggregateDeductions:{oneKnownErasure,fullUnionOneUnknownError},
 c446AggregateDeduction:{fullUnionQueries:27,maximumCompatibleKeysAtOneUnknownError:2,maximumAttainedWithinModel:true},
 artificialExamples:synth(),independentlyKnownExtraAnswerBags:0,newOriginalSourcesRead:false}));

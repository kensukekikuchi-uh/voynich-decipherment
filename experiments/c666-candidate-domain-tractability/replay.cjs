'use strict';
const reduction=(()=>{
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["fbe0e585cea25fb1c685efdc204f1aa104df5c3db34257cab1bf7c1d42c5776b","c456e2eb7b7654c016dd6fca55c212c120c4bf54e580cabc80e3208e384e5232"];
if(process.argv.length!==4)throw Error('pass earlier C659–665 archive result/method');
const p=JSON.parse(process.argv.slice(2).map((k,i)=>{const b=fs.readFileSync(k);if(sha(b)!==pins[i])throw Error('wrong predecessor');return b.toString('utf8')})[0]);
if(p.C660.forFixedExactlyTwoAlternativeUpperWordsPerRow!=='2-SAT')throw Error('expected earlier restriction');
const lit=(bit,a)=>a>0?((bit>>(a-1))&1):1-((bit>>(-a-1))&1);
const exactly=(row,b)=>row.reduce((a,c)=>a+lit(b,c),0)===1;
function convert(F,n){
 let V=n, G=[];
 for(const orig of F){
  if(orig.length!==3||orig.some(x=>x===0||Math.abs(x)>n))throw Error('expected a ternary Boolean formula');
  const a=Array.from({length:3},()=>++V), t=Array.from({length:3},()=>++V);
  G.push(a);for(let j=0;j<3;j++)G.push([a[j],-orig[j],t[j]]);
 }
 return [G,V];
}
function rows(G,N){
 const R=[];
 for(let j=1;j<=N;j++)R.push({out:[j-1],arms:[[2*j-2],[2*j-1]]});
 for(const C of G){
  const v=C.map(Math.abs), out=v.map(j=>j-1), arms=[];
  if(new Set(v).size!==3)throw Error('all three variables in each generated clause must be distinct');
  for(let i=0;i<8;i++){
    const z=Array.from({length:3},(_,j)=>(i>>j)&1);
    if(z.reduce((s,t,j)=>s+(C[j]>0?t:1-t),0)===1)
     arms.push(z.map((b,j)=>2*v[j]-2+b));
  }
  if(arms.length!==3)throw Error('exactly three ternary assignments');
  R.push({out,arms});
 }
 return R;
}
function rowModel(R,N,z){
 // Chosen source variant goes to target i; the other variant to dummy N+i.
 function apply(s){const i=s>>1,val=s&1;return val===((z>>i)&1)?i:N+i;}
 return R.every(({out,arms})=>arms.some(w=>w.every((s,i)=>apply(s)===out[i])));
}
let seed=928441;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed>>>10)%n;}
let cases=0, expandedTotal=0, modelsTrue=0, modelsFalse=0;
for(let i=0;i<72;i++){
 const n=3,F=i===0?[[1,1,1],[-1,-1,-1]]:
  Array.from({length:i%3===0?1:2},()=>Array.from({length:3},()=> (1+rnd(3))*(rnd(2)?1:-1)));
 const [G,K]=convert(F,n), W=rows(G,K), projection=new Set;
 if(K!==n+6*F.length||W.length!==n+10*F.length)throw Error('gadget accounting');
 for(let z=0;z<1<<K;z++){
  const a=G.every(row=>exactly(row,z)), b=rowModel(W,K,z);
  if(a!==b)throw Error('fixed-map encoding fails truth check');
  expandedTotal++;
  if(a)projection.add(z&((1<<n)-1));
 }
 const old=[];
 for(let z=0;z<1<<n;z++)if(F.every(r=>r.some(x=>lit(z,x))))old.push(z);
 if(JSON.stringify([...projection].sort((a,b)=>a-b))!==JSON.stringify(old))throw Error('original disjunction mismatch');
 cases++;if(old.length)modelsTrue++;else modelsFalse++;
}
if(!modelsFalse||!modelsTrue)throw Error('reduction validation needs both statuses');
const C666={ordinaryClauseToExactlyOneReduction:{newBooleanVariablesPerClause:6,exactlyOneClauseRowsPerClause:4},
 implicationWithSlackRequiresAtMostOneOfSelectorAndNegatedLiteral:true};
const C667={variableAddressRequiresChoosingOneOfTwoDistinctSourceSymbols:true,
 eachExactlyOneClauseYieldsExactlyThreeLocallyValidOrderedCandidateWords:true,
 reductionRowsForNVariablesMClauses:'N+10M',differentAllowedSourceSymbolsPerVariable:2,arbitraryAlphabetSizeAllowed:true};
const C668={decisionProblemGeneralSettingWithUpToThreeAlternatives:'NP-complete',
 hypothesisTestForTwoAlternativesRemains:'2-SAT',fixedSizeAlphabetOrPhysicalOrdinalGraphClaims:false};
const C669={syntheticBooleanFormulasChecked:cases,satisfiable:modelsTrue,unsatisfiable:modelsFalse,
 expandedTruthAssignmentsCheckedByTwoMethods:expandedTotal,originalDataRead:false,independentlyVerifiedManuscriptReadings:0};

return {C666,C667,C668,C669};})();
const bounded=(()=>{
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["fbe0e585cea25fb1c685efdc204f1aa104df5c3db34257cab1bf7c1d42c5776b","c456e2eb7b7654c016dd6fca55c212c120c4bf54e580cabc80e3208e384e5232"];
if(process.argv.length!==4)throw Error('pass archived C659–665 output and method');
const old=JSON.parse(process.argv.slice(2).map((x,i)=>{const b=fs.readFileSync(x);if(sha(b)!==pins[i])throw Error('older audit bundle drift');return b.toString('utf8')})[0]);
if(old.C660.forFixedExactlyTwoAlternativeUpperWordsPerRow!=='2-SAT')throw Error('unexpected prior result');
function merge(a,b){
 if(!a||!b)return null;
 const u=new Map(a),v=new Map(a.map(([x,y])=>[y,x]));
 for(const [x,y] of b){
  if((u.has(x)&&u.get(x)!==y)||(v.has(y)&&v.get(y)!==x))return null;
  u.set(x,y);v.set(y,x);
 }
 return [...u];
}
function partial(a,b){return a.length===b.length?merge([],Array.from(a,(v,i)=>[v,b[i]])):null}
function binary(sets,fixed){
 const R=sets.map(t=>[t[0]??null,t[1]??null].map(x=>merge(fixed,x))), J=R.length*2;
 const G=Array.from({length:J},()=>[]), H=Array.from({length:J},()=>[]);
 function add(u,v){G[u].push(v);H[v].push(u);}
 function forbid(a,b){add(a,b^1);add(b,a^1);}
 for(let i=0;i<R.length;i++){
  for(let k=0;k<2;k++)if(!R[i][k])forbid(2*i+k,2*i+k);
  for(let j=0;j<i;j++)for(let u=0;u<2;u++)for(let v=0;v<2;v++){
   if(R[i][u]&&R[j][v]&&!merge(R[i][u],R[j][v]))forbid(2*i+u,2*j+v);
  }
 }
 const seen=new Uint8Array(J), order=[];
 for(let u=0;u<J;u++)if(!seen[u]){
  const q=[[u,0]];seen[u]=1;
  while(q.length){const j=q.at(-1), e=G[j[0]];
   if(j[1]===e.length){order.push(j[0]);q.pop();continue}
   const v=e[j[1]++];if(!seen[v]){seen[v]=1;q.push([v,0])}
  }
 }
 const comp=new Int32Array(J).fill(-1);let c=0;
 for(const u of order.reverse())if(comp[u]<0){
  const q=[u];comp[u]=c;
  while(q.length){const v=q.pop();for(const w of H[v])if(comp[w]<0){comp[w]=c;q.push(w)}}
  c++;
 }
 for(let u=0;u<J;u+=2)if(comp[u]===comp[u+1])return false;
 return true;
}
function solve(R,budget){
 const grouped=R.map(({arms,out})=>[...new Set(arms.map(a=>JSON.stringify(partial(a,out))))].map(JSON.parse).filter(Boolean));
 if(grouped.some(x=>!x.length))return {status:'incompatible',visits:0,leaves:0,r:null};
 const W=grouped.filter(x=>x.length>2).sort((a,b)=>a.length-b.length), B=grouped.filter(x=>x.length<=2);
 const bound=W.reduce((n,x)=>n*BigInt(x.length),1n);
 let visits=0,leaves=0;
 function rec(i,fixed){
  if(visits>=budget)return null;visits++;
  if(i===W.length){leaves++;return binary(B,fixed)}
  for(const a of W[i]){
   const next=merge(fixed,a);if(!next)continue;
   const s=rec(i+1,next);
   if(s!==false)return s;
  }
  return false;
 }
 const x=rec(0,[]);
 if(BigInt(leaves)>bound)throw Error('wide-row leaf bound failed');
 return {status:x===null?'unassessed':x?'compatible':'incompatible',visits,leaves,r:W.length,leafBound:bound.toString()};
}
const src=['a','b','c'], out=['w','x','y','z'], keys=[];
for(const a of out)for(const b of out)for(const c of out)if(a!==b&&a!==c&&b!==c)keys.push({a,b,c});
const map=(s,k)=>Array.from(s,x=>k[x]).join('');
const brute=R=>keys.some(k=>R.every(x=>x.arms.some(a=>map(a,k)===x.out)));
let seed=622197, checked=0, sat=0, unsat=0, unknown=0, boundSkipped=0, wide=0;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>9)%n;};
const word=(x,n)=>Array.from({length:n},()=>x[rnd(x.length)]).join('');
for(let i=0;i<1024;i++){
 const R=[], key=keys[rnd(keys.length)], terms=i%15===0?0:1+rnd(8);
 for(let j=0;j<terms;j++){
  const L=1+rnd(3), C=1+rnd(6), arms=Array.from({length:C},()=>word(src,i%5?L:1+rnd(3)));
  const observed=i%2?map(arms[rnd(C)],key):word(out,L);
  R.push({arms,out:observed});
 }
 const truth=brute(R)?'compatible':'incompatible';
 const e=solve(R,Infinity), limited=solve(R,2);
 if(e.status!==truth||limited.status!=='unassessed'&&limited.status!==truth)throw Error('exact solver or budgeted verdict disagrees');
 if(e.r>0)wide++;
 if(e.status==='compatible')sat++;else unsat++;
 if(limited.status==='unassessed')unknown++;
 if(e.r===null)boundSkipped++;
 checked++;
}
if(!wide||!unknown||!sat||!unsat)throw Error('fixture lacks coverage');
const C670={branchesOnRowsWithMoreThanTwoLocallyValidDistinctMaps:true,leafBoundAtMostProductOfWideArmCounts:true,remainingFixedBindingsAndTwoChoicePartSolvedBy2SAT:true,actualWideRowsInManuscriptKnown:false};
const C671={completeOnlyOnWitnessOrExhaustion:true,nodeBudgetCanReturnUnassessed:true,syntheticTables:checked,
 withSomeWideRows:wide,compatible:sat,incompatible:unsat,budgetTwoStillUnassessed:unknown,
 completelyInvalidLocalRowRejectedWithoutBranching:boundSkipped,exhaustiveThreeToFourInjections:keys.length};
const C672={candidateSelectionInTestNotLicensedByFitOnThatTest:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0};

return {C670,C671,C672};})();
console.log(JSON.stringify({...reduction,...bounded}));

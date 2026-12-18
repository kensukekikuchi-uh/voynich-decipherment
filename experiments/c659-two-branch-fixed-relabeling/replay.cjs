'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3932231a875995f944d1f7d1fc8eab7522aa7c43acf89ffbffe254e0578d774e","3e01976cc304e703fd81fb23475fa113e8247e5167554c45256dea94a0a275f6"];
if(process.argv.length!==4)throw Error('pass C605–607 archive output and method');
const old=JSON.parse(process.argv.slice(2).map((x,i)=>{const b=fs.readFileSync(x);if(sha(b)!==pins[i])throw Error('archive drift');return b.toString('utf8')})[0]);
function local(s,t){
 if(s.length!==t.length)return null;
 const a=new Map(),b=new Map();
 for(let i=0;i<s.length;i++){
  const x=s[i],y=t[i];
  if((a.has(x)&&a.get(x)!==y)||(b.has(y)&&b.get(y)!==x))return null;
  a.set(x,y);b.set(y,x);
 }
 return [...a.entries()];
}
function sat(triples){
 const edges=[], vars=new Map(), pairs=[];
 const fresh=()=>{const i=edges.length;edges.push([],[]);return i;}, slots=triples.map(fresh);
 function m(a,b){
  const k=a+':'+b;
  if(!vars.has(k)){
    const id=fresh();vars.set(k,id);pairs.push([a,b,id]);
  }
  return vars.get(k);
 }
 function clause(a,b){edges[a^1].push(b);edges[b^1].push(a)}
 for(const [i,[L,R,t]] of triples.entries()){
  for(const side of [0,1]){
   // slots[i] denotes left selected, slots[i]^1 denotes right selected.
   const s=slots[i]^side, map=local(side?R:L,t);
   if(!map)clause(s^1,s^1);
   else for(const [a,b] of map)clause(s^1,m(a,b));
  }
 }
 for(const [i,[x,y,u]] of pairs.entries())for(const [a,b,v] of pairs.slice(i+1))
  if((x===a&&y!==b)||(x!==a&&y===b))clause(u^1,v^1);
 const rev=edges.map(()=>[]);
 for(const [j,row] of edges.entries())for(const k of row)rev[k].push(j);
 const seen=new Set(), order=[];
 // Iterative postorder, avoiding recursive depth assumptions.
 for(let i=0;i<edges.length;i++)if(!seen.has(i)){
  const st=[[i,0]];seen.add(i);
  while(st.length){const r=st.at(-1), e=edges[r[0]];
   if(r[1]>=e.length){order.push(r[0]);st.pop();continue}
   const j=e[r[1]++];if(!seen.has(j)){seen.add(j);st.push([j,0])}
  }
 }
 const comp=new Int32Array(edges.length).fill(-1);let c=0;
 for(const i of order.reverse())if(comp[i]===-1){
  comp[i]=c;const st=[i];
  while(st.length){const x=st.pop();for(const j of rev[x])if(comp[j]===-1){comp[j]=c;st.push(j)}}
  c++;
 }
 for(let j=0;j<edges.length;j+=2)if(comp[j]===comp[j+1])return false;
 return true;
}
const C659=[];
for(const cell of old.C605){
 const [H,N]=cell.exactCopyOracleMatchesOutOfEligible,R=(H+cell.rightMinusLeft)/2,L=H-R, n=N-L-R;
 if(n<4)throw Error('not enough nonhits for example');
 const X=[...Array(L).fill(['pq','rs','pq']),...Array(R).fill(['rs','pq','pq']),
  ['ab','ac','xy'],['ab','ac','xy'],['db','dc','zy'],['db','dc','zy'],
  ...Array(n-4).fill(['ab','ac','xy'])].map(x=>x.slice());
 const Y=X.map(x=>x.slice());
 [Y[H+1][2],Y[H+2][2]]=[Y[H+2][2],Y[H+1][2]];
 const stats=r=>[r.length,r.filter(x=>x[0]===x[2]).length,r.filter(x=>x[1]===x[2]).length];
 if(String(stats(X))!==String([N,L,R])||String(stats(Y))!==String([N,L,R])||
  ![X,Y].every(a=>a.every(([l,r,t])=>local(l,t)&&local(r,t)))||
  ![0,1,2].every(j=>X.map(x=>x[j]).sort().join(',')===Y.map(x=>x[j]).sort().join(','))||
  !sat(X)||sat(Y))throw Error('synthetic contrast failed');
 C659.push({editionOfCountTemplate:cell.edition,lowerQuireParity:cell.lowerQuireParity,observedCountTemplate:[N,L,R],
  syntheticSameColumnMarginalAndAllLocalShapeFeasibility:true,syntheticCaseOneJointlyFeasible:true,
  syntheticCaseTwoJointlyFeasible:false});
}
const C660={forFixedExactlyTwoAlternativeUpperWordsPerRow:'2-SAT',usesAuxiliaryBinaryVariablesForCharacterBindings:true,
 actualFixedReadoutFeasibilityUnassessed:true,expandedSixCandidateCaseNotImplied:true};
const C661={neededOutcome:['local eligibility counts','frozen-scope joint compatibility or unscored','held-opportunity performance with map and eligible branches frozen'],
 countTemplatesNotAReproductionOfHistoricalGeometry:true};

const src=['a','b','c'], out=['w','x','y','z'], keys=[];
for(const x of out)for(const y of out)for(const z of out)if(x!==y&&x!==z&&y!==z)
 keys.push(Object.fromEntries(src.map((a,i)=>[a,[x,y,z][i]])));
const apply=(w,key)=>[...w].map(a=>key[a]).join('');
function brute(R){return keys.some(key=>R.every(([l,r,t])=>apply(l,key)===t||apply(r,key)===t))}

function compile(triples) {
 const slots=triples.map((_,i)=>2*i), binding=new Map(), tbl=[];
 const clauses=[];
 function atom(a,b){
  const k=a+':'+b;
  if(!binding.has(k)){
   const x=2*(slots.length+binding.size);
   binding.set(k,x);tbl.push([a,b,x]);
  }
  return binding.get(k);
 }
 for(const [i,[L,R,T]] of triples.entries())for(const side of [0,1]){
  const s=slots[i]^side, p=local(side?R:L,T);
  if(!p)clauses.push([s^1,s^1,i]);
  else for(const [x,y] of p)clauses.push([s^1,atom(x,y),i]);
 }
 for(const [i,[a,b,x]] of tbl.entries())for(const [c,d,y] of tbl.slice(i+1))
  if((a===c&&b!==d)||(a!==c&&b===d))clauses.push([x^1,y^1,null]);
 return {rows:triples.length,n:2*(slots.length+binding.size),clauses};
}
function certificate(g,ignored){
 const edges=Array.from({length:g.n},()=>[]);
 for(const [a,b,r] of g.clauses)if(r===null||!ignored.has(r)){
  edges[a^1].push([b,r]);edges[b^1].push([a,r]);
 }
 function path(a,b){
  const st=[a],came=new Map([[a,null]]);
  for(let i=0;i<st.length;i++){
   const c=st[i];if(c===b)break;
   for(const [d,r] of edges[c])if(!came.has(d)){
    came.set(d,[c,r]);st.push(d);
   }
  }
  if(!came.has(b))return null;
  const rows=new Set();let d=b;
  while(d!==a){const [p,r]=came.get(d);if(r!==null)rows.add(r);d=p}
  return rows;
 }
 for(let x=0;x<g.n;x+=2){
  const a=path(x,x^1);
  if(a===null)continue;
  const b=path(x^1,x);
  if(b!==null)return new Set([...a,...b]);
 }
 return null;
}
let restorationWithOne=0, withoutOne=0, noCoreCase=0, certificatesTotal=0, maxPacked=0, subsetsBelowBoundChecked=0;
function verifyRowDeletion(R,isSat){
 const f=compile(R), core=certificate(f,new Set());
 if((core===null)!==isSat)throw Error('path witnesses disagree with base solver');
 if(core===null){noCoreCase++;return}
 if(!core.size)throw Error('global binding constraints cannot contradict with all choices absent');
 let viaCore=false, bruteOne=false;
 for(let i=0;i<R.length;i++){
  const byBrute=brute(R.filter((_,j)=>i!==j));
  if(byBrute)bruteOne=true;
  if(core.has(i)&&certificate(f,new Set([i]))===null)viaCore=true;
 }
 if(viaCore!==bruteOne)throw Error('certificate missed a restoring erasure');
 if(viaCore)restorationWithOne++;else withoutOne++;
 let all=new Set(),k=0;
 for(let tail=core;tail!==null;tail=certificate(f,all)){
  if(!tail.size||[...tail].some(i=>all.has(i)))throw Error('non-disjoint certificate');
  tail.forEach(i=>all.add(i));k++;
 }
 certificatesTotal+=k;maxPacked=Math.max(maxPacked,k);
 for(let s=0;s<(1<<R.length);s++){
  let count=0;for(let i=0;i<R.length;i++)if(s>>i&1)count++;
  if(count>=k)continue;subsetsBelowBoundChecked++;
  if(brute(R.filter((_,i)=>!(s>>i&1))))throw Error('packing claim failed');
 }
}

let seed=491557, passed=0, failed=0;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n;};
const word=(p)=>Array.from({length:1+rnd(3)},()=>p[rnd(p.length)]).join('');
for(let i=0;i<800;i++){
 const known=keys[rnd(keys.length)], R=[];
 const n=i%25===0?0:1+rnd(9);
 for(let j=0;j<n;j++){
  const L=word(src),R0=word(src), t=i%2===0?apply(rnd(2)?L:R0,known):word(out);
  R.push([L,R0,t]);
 }
 if(i%7===1&&R.length){
  const m=rnd(R.length), o=R[m][2].split(''), k=rnd(o.length);
  o[k]=out[(out.indexOf(o[k])+1+rnd(out.length-1))%out.length];
  R[m][2]=o.join('');
 }
 const a=sat(R), b=brute(R);
 if(a!==b)throw Error('independent injection enumeration disagrees');
 if(a)passed++;else failed++;
 verifyRowDeletion(R,a);
}
if(!passed||!failed)throw Error('no positive or negative coverage');
const C662={syntheticTriplesControlTables:passed+failed,possibleExplicitGlobalInjectionsPerBruteEnumeration:keys.length,
  satisfiable:passed,unsatisfiable:failed,matchingIndependentFullInjectionEnumeration:passed+failed,notManuscriptObservations:true};

const C663={oneKnownEntireRowErasureSearchCanBeRestrictedToTheRowsInAnyGivenContradictionProof:true,
 bindingConflictsRemainGlobalEvenForUnusedAtoms:true,
 syntheticUnsatisfiableTablesChecked:failed,syntheticRestoredAfterSomeOneRowErasure:restorationWithOne,
 syntheticNotRestoredByAnyOneRowErasure:withoutOne};
const C664={disjointRowSupportProofsProvideNecessaryErasureLowerBound:true,
 totalPackedContradictionProofsAcrossSyntheticTables:certificatesTotal,maximumPackedInOneSyntheticTable:maxPacked,
 subsetsBruteCheckedBelowPackingBound:subsetsBelowBoundChecked};
const C665={erasureProofNotACertificateOfASingleWrongObservedGlyph:true,candidateUniverseFrozen:true,
 actualManuscriptWitnessOrErasureVerdictObserved:false};
console.log(JSON.stringify({C659,C660,C661,C662,C663,C664,C665,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

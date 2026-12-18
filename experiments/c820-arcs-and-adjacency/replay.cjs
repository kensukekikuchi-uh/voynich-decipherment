'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('fixed prior anonymous numeric-gate archive required');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='73e2d6e0b9b6cfe87c0e2a2cc5658d156a162d0dc7d3a74e2973fd159be4d67f')throw Error('unexpected predecessor hash');
const old=Object.assign({},...String(b).trim().split('\n').map(JSON.parse));
if(!old.C813.modelAssumesNumericCyclicNeighborPreservation||
   old.C813.unrestrictedStartAndDirectionAssignmentsUnderThatAssumption!==60)
 throw Error('earlier cyclic model gate');
const ks=n=>Array.from({length:n},(_,i)=>i),
 mod=(x,n)=>((x%n)+n)%n,
 fact=n=>ks(n).reduce((a,i)=>a*BigInt(i+1),1n);
const N=30;
const funcs=[1,-1].flatMap(s=>ks(N).map(a=>[s,a]));
const num=([s,a],i)=>mod(a+s*i,N);
let arcs=0;
for(let ell=1;ell<N;ell++)for(let p=0;p<N;p++)for(let b=0;b<N;b++){
 const arc=ks(ell).map(i=>mod(p+i,N)),valueSet=new Set(ks(ell).map(i=>mod(b+i,N)));
 const matches=funcs.filter(f=>arc.every(i=>valueSet.has(num(f,i))));
 if(matches.length!==2||matches.some((f,i)=>f[0]!==[1,-1][i]||
  f[1]!==mod(i===0?b-p:b+p+ell-1,N)))throw Error('known arc correspondence');
 const identical=ks(N).filter(i=>num(matches[0],i)===num(matches[1],i));
 if(identical.length!==(ell%2?2:0)||identical.some(i=>mod(2*(i-p),N)!==ell-1))
   throw Error('arc anchor distance');
 arcs++;
}
const C820={predecessorNumericCyclicAdjacencyAssumed:true,
 arcConstraintCombinationsChecked:arcs,whenPhysicalArcAndProperCyclicNumericIntervalAreIndependentlyLinked:2,
 fixingTheComplementaryValueSetAddsNoConstraint:true,agreementPositionsOfTheTwoOrientations:{oddArc:2,evenArc:0},
 fifteenPhysicalSlotsAndUnknownCyclicIntervalStart:60,
 fifteenPhysicalSlotsAndNonWrappingNumericIntervalOfUnknownStart:32,
 bothComplementaryArcsNonWrappingAndStartUnknown:4,
 noIndependentlyEstablishedManuscriptPhysicalArcWithNumericInterval:true};
function factors(n,edges){
 const adj=ks(n).map(()=>[]);
 for(const [i,j] of edges){adj[i].push(j);adj[j].push(i);}
 if(adj.some(x=>x.length>2))return {reason:'degree bigger than two',n:0n};
 const seen=new Set(),groups=[];
 for(const [v,dirs] of adj.entries()){
  if(seen.has(v))continue;
  seen.add(v); const stack=[v],g=[];
  while(stack.length){
   const p=stack.pop();g.push(p);
   for(const y of adj[p])if(!seen.has(y)){stack.push(y);seen.add(y);}
  }
  groups.push(g);
 }
 for(const g of groups)if(g.every(v=>adj[v].length===2)){
  if(g.length!==n)return {reason:'proper closed component',n:0n};
  return {reason:'whole cycle',n:2n*BigInt(n)};
 }
 const k=groups.length,r=groups.filter(g=>g.length>=2).length;
 return {reason:'all path components',n:BigInt(n)*fact(k-1)*(2n**BigInt(r))};
}
const ring=ks(N).map(i=>[i,(i+1)%N]);
const r=drop=>factors(N,ring.filter((_,i)=>!drop.includes(i))).n.toString();
const C821={numericCyclicNeighborsRequiredForPositiveEdges:true,
 modelUnknownPhysicalEdgesDoNotProhibitNumericAdjacency:true,
 countingModelOnPathComponents:'N*(k-1)!*2^r, r counts path components of at least two vertices',
 candidateCountsOnThirtyWithKnownEdges:{all:r([]),oneUnknown:r([0]),twoSeparatedUnknown:r([0,14]),twoAdjacentUnknown:r([0,1])},
 closedPhysicalCycleSatisfyingAssignmentsAcrossTheseScopes:'60',
 oneUnknownEdgeIsForcedByTheOtherTwentyNineInThisModel:true,
 actualKnownOrMissingEdgeSetUnobserved:true};
function perms(a){
 if(!a.length)return [[]];
 return a.flatMap((v,i)=>perms(a.slice(0,i).concat(a.slice(i+1))).map(t=>[v,...t]));
}
let graphs=0;
for(const n of [3,4,5]){
 const numAssign=perms(ks(n)),pair=ks(n).flatMap(i=>ks(n).filter(j=>j>i).map(j=>[i,j]));
 for(let mask=0;mask<(1<<pair.length);mask++){
  const es=pair.filter((_,j)=>mask&(1<<j)),est=factors(n,es).n;
  const real=numAssign.filter(p=>es.every(([i,j])=>mod(p[i]-p[j],n)===1||mod(p[i]-p[j],n)===n-1)).length;
  if(est!==BigInt(real))throw Error('graph embedding count');
  graphs++;
 }
}
const C822={alphabetBijectiveOverAllSlotsAndGraphSimple:true,
 anyRequiredVertexDegreeMoreThanTwoRulesOutNumericNeighborModel:true,
 anyProperRequiredClosedComponentRulesOutNumericNeighborModel:true,
 ifNeitherObstructionThenPathsOrWholeCycleAdmitSomeAssignment:true,
 syntheticGraphsWithThreeFourOrFiveVerticesChecked:graphs,
 actualDegreeOrClosedComponentInIndependentlyVerifiedNumericLinksUnknown:true,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const d of [{C820},{C821},{C822}])console.log(JSON.stringify(d));

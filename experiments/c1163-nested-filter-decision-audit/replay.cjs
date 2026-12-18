'use strict';
const data={"d1g":{"all":[45,45,36,9,0,0,37],"present":[45,45,36,9,0,0,37]},"d1e":{"all":[45,45,45,0,0,0,0],"present":[45,45,45,0,0,0,0]},"d2g":{"all":[45,10,4,6,22,13,1698],"present":[10,10,4,6,0,0,358]},"d2e":{"all":[45,10,8,2,4,31,10],"present":[10,10,8,2,0,0,3]},"eras":{"all":[45,10,8,2,4,31,12],"present":[10,10,8,2,0,0,3]},"error":{"all":[45,10,7,3,4,31,13],"present":[10,10,7,3,0,0,4]}};
function gcd(a,b){return b?gcd(b,a%b):a}
function f(a,b){a=BigInt(a);b=BigInt(b);const g=gcd(a,b);return [a/g,b/g]}
function plus(a,b){return f(a[0]*b[1]+b[0]*a[1],a[1]*b[1])}
function compare(a,b){return a[0]*b[1]-b[0]*a[1]}
function enc(a){return a.map(Number)}
function repart(total,n){
 const q=Math.floor(total/n),r=total%n;
 return [Array.from({length:n},(_,i)=>q+Number(i<r)),
   Array.from({length:n},(_,i)=>i?1:total-n+1)];
}
function sumUniform(x,base){return x.reduce((a,b)=>plus(a,f(1,1+b)),f(base,1))}
function profile(q){
 const a=q.all,p=q.present, n=p[3], r=p[6], k=p[2], returned=a[2]+a[3]+a[4],hits=a[2]+a[3];
 const [lo,hi]=repart(r,n), L=sumUniform(lo,k),H=sumUniform(hi,k);
 return {returned,trueCandidateQueries:hits,uniformQueryThenCandidateConditional:[enc(f(L[0],L[1]*BigInt(returned))),enc(f(H[0],H[1]*BigInt(returned)))],
   uniformAcceptedEdgeCorrectFraction:enc(f(hits,hits+a[6])),edgeWeightedNotQueryWeighted:true,
   candidateCountConstructions:[lo,hi],doesNotMeasureARankingPolicy:true}
}
function* parts(n,k,lo=1){
 if(k===0){if(n===0)yield [];return}
 for(let i=lo;i<=n-(k-1)*lo;i++)for(const z of parts(n-i,k-1,i))yield [i,...z];
}
let trials=0;
for(let n=1;n<=5;n++)for(let sum=n;sum<=15;sum++){
 const [lo,hi]=repart(sum,n),a=sumUniform(lo,0),b=sumUniform(hi,0);
 for(const x of parts(sum,n)){const f0=sumUniform(x,0);if(compare(f0,a)<0n||compare(f0,b)>0n)throw Error('convex envelope');trials++}
}
const eWrongOnly=data.d2e.all[4],eWrongEdges=data.d2e.all[6]-data.d2e.present[6];
const wrongSingles=new Set([...parts(eWrongEdges,eWrongOnly)].map(x=>x.filter(t=>t===1).length));
const changes=[];
for(let c=22;c<=28;c++)for(const s of [...wrongSingles].sort((a,b)=>a-b))changes.push({c,s,range:[Math.max(0,c-28+s),Math.min(s,c-22)]});
const output={
 C1163:{scope:'old clean E criterion adds exact signature to clean G on same candidates of same known queries',perQueryNested:true,actualScope45:true,D1ChangedQueries:9},
 C1164:{D2TruthInDictionaryQueries:10,truthNotInDictionaryQueries:35,correctWithRivalsBecomeUnique:4,wrongOnlyBecomeEmpty:18,totalChangedCandidateSetsRange:[22,28],wrongCandidateEdges:[1698,10],wrongEdgesByPresent:[358,3],wrongEdgesByAbsent:[1340,7]},
 C1165:{stricterFilterCannotAddFalseEdgeButCanMakeFalseSingleton:true,possibleNewlyFalseSingletonCount:[0,3],actualNewFalseSingletonCountKnown:false,conditionalOnChangedCountAndStrictFalseSingletons:changes},
 C1166:{uniformQueryThenUniformCandidateIsCounterfactual:true,cleanG:profile(data.d2g),cleanE:profile(data.d2e),erasE:profile(data.eras),unmarkedE:profile(data.error),syntheticConvexityCompositionsChecked:trials},
 C1167:{trueIncludedCoverageRemainsD2:[10,45],candidatePositiveQueriesGThenE:[32,14],neitherKnownQueryProbabilityIsManuscriptLikelihood:true},
 C1168:{retainedOperationalEvidence:'truth-in-dictionary flag must be obtained independently, exact singleton is not confirmation',noNewWordIDsOrOriginalInputsRead:true,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(output)+'\n');

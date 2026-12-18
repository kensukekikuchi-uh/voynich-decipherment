'use strict';
const phases=Array.from({length:5},(_,r)=>Array.from({length:45},(_,j)=>j).filter(j=>j%5===r));
function gcd(a,b){return b?gcd(b,a%b):a}
function f(a,b){const g=gcd(a,b);return [a/g,b/g]}
function sum(a,b){return f(a[0]*b[1]+a[1]*b[0],a[1]*b[1])}
function cmp(a,b){return a[0]*b[1]-b[0]*a[1]}
function counts(A){
 const K=A.filter(e=>e>0).length,emax=Math.max(...A),d=Math.max(emax,Math.ceil(10/K));
 const r=Math.min(4,Math.ceil(d/2));
 const denom=A.map(e=>e===0?f(r,r-1):e===1?[8,7]:e===9?[0,1]:[1,1]).reduce(sum,[0,1]);
 return {r,d,denom,z:5-K};
}
const worstByZeros=Array(4).fill(null);let alloc=0;
function enumA(A,n){
 if(A.length<5){for(let i=0;i<=Math.min(9,n);i++)enumA(A.concat(i),n-i);return;}
 if(n)return;alloc++;const a=counts(A);
 if(!worstByZeros[a.z]||cmp(a.denom,worstByZeros[a.z].weightSum)>0)worstByZeros[a.z]={weightSum:a.denom,example:A};
}
enumA([],10);
function edges(S,P){
 const all=[];
 for(let a=0;a<9;a++)for(let b=a+1;b<9;b++)if(P.some(x=>S.every((y,i)=>i===a||i===b||Math.abs(x-y)>=5)))all.push([a,b]);
 return all;
}
function matching(E){
 const memo=new Map();
 function solve(F){if(!F)return 0;if(memo.has(F))return memo.get(F);
 let k=0;while(!(F&(1<<k)))k++;
 const base=F&~(1<<k);let ans=solve(base);
 for(const [a,b]of E){
  if(a!==k&&b!==k)continue;const c=a===k?b:a;
  if(base&(1<<c))ans=Math.max(ans,1+solve(base&~(1<<c)));
 }
 memo.set(F,ans);return ans;
 }
 return solve(511);
}
const sample=[2,3,4,7,8,9,13,14,18,19];
const upperExample=[0,1].map(i=>{
 const E=edges(phases[i],sample);
 if(!E.every(x=>x.includes(1)||x.includes(3)))throw Error('two-vertex cover');
 if(matching(E)!==2)throw Error('matching witness');
 return {zeroPhase:i,allowedDeletionPairsAsPhaseOffsets:E,twoVertexCover:[1,3]};
});
let seed=8332;const rng=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n};let test=0;
for(let i=0;i<500;i++){
 const q=new Set();while(q.size<10)q.add(rng(45));const P=[...q],A=phases.map(z=>z.filter(x=>q.has(x)).length);
 const C=counts(A);
 for(let j=0;j<5;j++)if(!A[j]){
  if(matching(edges(phases[j],P))<C.r)throw Error('zero phase matching');
  test++;
 }
}
const out={
 C1139:{sameAnonymousDesign45ByFive:true,selectExactlyEightWithExposure:true,givenFrozenExposureCount:10,actualMaskKnown:false},
 C1140:{zeroExposurePhaseUsesDisjointRemovalPairs:true,nonemptyGapLowerBound:'max(largest positive phase exposure count, ceil(10 / number of positive phases))',removalMatchingLowerBound:'min(4,ceil(number of nonempty gaps/2))',syntheticZeroPhaseChecks:test},
 C1141:{conditionedInclusionBoundsByPositiveCount:[{e:0,min:'1-1/r'},{e:1,min:[7,8]},{e:'2 to 8',min:[1,1]},{e:9,unexposedTargets:0}],mixPhaseWeightsByInverseLocalBound:true},
 C1142:{exactExposureCountConfigurations:alloc,weightSumMaxByZeroPhaseCount:worstByZeros,universalMinimumUnexposedInclusionForThisPolicy:[1,7]},
 C1143:{possibleMaskShowingPhaseLocalUpperBound:sample,witness:upperExample,upperBoundForThisPhaseLocalPolicyFamily:[1,7],unrestrictedOptimalWorstCaseNotDetermined:true},
 C1144:{actualExposureOrErrorsRead:false,sourceDataRead:false,manuscriptReadingConfirmed:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

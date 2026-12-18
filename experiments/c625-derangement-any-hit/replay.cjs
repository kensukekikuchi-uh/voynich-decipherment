'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60","6595554322dbbf889b51267d868a10cdeea521c1f33daef61aab64f01a1f77f2"];
if(process.argv.length!==4)throw Error('pass C247–248 archived output and replay');
const q=JSON.parse(process.argv.slice(2).map((p,i)=>{const bytes=fs.readFileSync(p);if(sha(bytes)!==pins[i])throw Error('prior archive drift');return bytes.toString('utf8')})[0]);
const [E,S]=q[1][0][0], sum=x=>x.reduce((a,b)=>a+b,0), n=sum(E.slice(0,4));
if(n!==77||sum(S.slice(0,4))!==n)throw Error('wrong indexed comparison');
const fact=[1n];for(let i=1;i<=n;i++)fact[i]=fact[i-1]*BigInt(i);
const choose=(n,m)=>m>n?0n:fact[n]/(fact[m]*fact[n-m]);
const excluded=(m,r)=>{let t=0n;for(let k=0;k<=r;k++)t+=BigInt(k%2?-1:1)*choose(r,k)*fact[m-k];return t;};
const D=excluded(n,n), pmin2=excluded(n-2,n-2), pmax2=excluded(n-2,n-4);
if(D%(BigInt(n)-1n)!==0n)throw Error('marginal exact denominator mismatch');
const one=D/BigInt(n-1), bin=k=>k*(k-1)/2;
const hex=1000000n;
function outward(lo,hi,d=D){return [Number(lo*hex/d),Number((hi*hex+d-1n)/d)]}
function balancedMin(m,w){const a=Math.floor(m/w),b=m%w;return (w-b)*bin(a)+b*bin(a+1)}
function columnMax(m,w){const a=Math.floor(m/w),b=m%w;return a*bin(w)+bin(b)}
const C625={chapterIndices:n,null:'uniform index derangement',
 perOffDiagonalHitProbability:[1,n-1],denominatorAllDerangements:D.toString(),
 smallestPossibleJointNumeratorForTwoCompatibleEdges:pmin2.toString(),
 largestPossibleJointNumeratorForTwoCompatibleEdges:pmax2.toString()};
const C626={};
for(const [key,a] of [['exact',E],['relaxedEnding',S]]){
 const M=a[4], W=a[1]+a[2];
 const incompatible=balancedMin(M,W), pairUpper=bin(M)-incompatible;
 const pairLower=Math.max(0,bin(M)-bin(M-W+1)-columnMax(M,W));
 const mu=BigInt(M)*one, lower=mu-BigInt(pairUpper)*pmax2;
 // 1{K>=1}<=K-2*binom(K,2)/W since K<=W.
 const upNumer=BigInt(W)*mu-2n*BigInt(pairLower)*pmin2, upDen=BigInt(W)*D;
 C626[key]={offDiagonalHits:M,hitBearingQueryRows:W,
  compatibleUnorderedPairCountBounds:[pairLower,pairUpper],
  meanMatches:[M,n-1], probabilityOfAnyMatchConservativeMillionthBounds:[outward(lower,mu)[0],outward(upNumer,upNumer,upDen)[1]]};
}
const change=S[4]-E[4], w=S[1]+S[2], e=E[1]+E[2], comp=bin(change)-balancedMin(change,w), m=BigInt(change)*one;
if(w<e||change<w-e)throw Error('ending-relaxed candidates must include exact candidates');
const consideredPairs=bin(S[4])-bin(E[4]);
const incompatibleInConsideredPairsAtLeast=change-(w-e);
const C627={assumesNestedHits:true,newWrongBearingRows:w-e,
 incompatibleSameRowPairsInvolvingNewEdgesAtLeast:incompatibleInConsideredPairsAtLeast,
 probabilityOfRelaxedHitButNoExactHitConservativeMillionthBounds:
  outward(m-BigInt(consideredPairs-incompatibleInConsideredPairsAtLeast)*pmax2,m)};
const C628={newRelaxedOnlyOffDiagonalPairs:change,meanNewRelaxedOnlyHits:[change,n-1],
 probabilityAtLeastOneNewRelaxedOnlyHitEvenIfAnExactHitAlsoOccursConservativeMillionthBounds:outward(m-BigInt(comp)*pmax2,m)};
console.log(JSON.stringify({C625,C626,C627,C628,artifactIsAnalyticalNotAComputedActualPermutationHistogram:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

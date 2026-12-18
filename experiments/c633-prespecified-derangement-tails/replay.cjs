'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60","6595554322dbbf889b51267d868a10cdeea521c1f33daef61aab64f01a1f77f2"];
if(process.argv.length!==4)throw Error('pass C247–248 aggregate and method');
const z=JSON.parse(process.argv.slice(2).map((x,i)=>{const b=fs.readFileSync(x);if(sha(b)!==pins[i])throw Error('prior mismatch');return b.toString('utf8')})[0]);
const [E,S]=z[1][0][0], N=E.slice(0,4).reduce((a,b)=>a+b,0);
if(N!==77||S.slice(0,4).reduce((a,b)=>a+b,0)!==N)throw Error('wrong archived universe');
const fact=[1n];for(let i=1;i<=N;i++)fact[i]=fact[i-1]*BigInt(i);
const bin=(m,k)=>k>m?0n:fact[m]/(fact[k]*fact[m-k]);
function countWithForbiddenFixedCells(m,r){let n=0n;for(let i=0;i<=r;i++)n+=BigInt(i%2?-1:1)*bin(r,i)*fact[m-i];return n}
const D=countWithForbiddenFixedCells(N,N), C633={}, C634={}, C635={};
for(const [name,q] of [['exact',E],['relaxed',S]]){
 const M=q[4], w=q[1]+q[2], low=Math.floor(M/w), nHigh=M%w;
 const deg=Array.from({length:w},(_,i)=>low+(i<nHigh?1:0));
 const e=Array.from({length:9},(_,k)=>k===0?1n:0n);
 for(const d of deg)for(let k=8;k>=1;k--)e[k]+=BigInt(d)*e[k-1];
 const up=[D];
 for(let k=1;k<=8;k++){const v=e[k]*countWithForbiddenFixedCells(N-k,Math.max(0,N-2*k));up[k]=v>D?D:v}
 C633[name]=up.slice(1).map((v,j)=>({threshold:j+1,distinctRowEdgeTupleUpperCount:e[j+1].toString(),
  probabilityTailUpperBoundOutwardPartsPerBillion:Number((v*1000000000n + D-1n)/D)}));
 C634[name]=[1,10,100].map(s=>({numberOfPrespecifiedMarginalNullEvaluations:s,
  lowestThresholdCertifiedByThisBoundForFamilyProbabilityStrictlyBelowOnePercent:
   up.findIndex((v,k)=>k>0&&BigInt(100*s)*v<D)}));
 if(M<=w||w<2)throw Error('wrong-pair structure differs');
 C635[name]={someFullyWrongAssignmentCanAchieveAtLeastTwoMatches:true,uniformWrongAssignmentProbabilityAtLeastTwoCeilingIsNotForThatOptimizer:true};
}
console.log(JSON.stringify({C633,C634,C635,inferenceOutsideThisFixedIndexNull:false,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

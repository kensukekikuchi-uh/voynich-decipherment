'use strict';
// Deterministic artificial answer fixtures. This program opens no input.
const sum=x=>x.reduce((a,b)=>a+b,0), pop=x=>x.toString(2).replace(/0/g,'').length;
let pairCases=0, thresholdChecks=0, unrestrictedTwoCandidateCommonReplies=0;
for(let n=1;n<=5;n++){
 const read=[];
 for(let k=0;k<3**n;k++){
   let a=k;const rows=[];
   while(rows.length<n){rows.push(a%3);a=Math.floor(a/3)}
   read.push(rows);
 }
 for(let x=0;x<1<<n;x++)for(let y=x+1;y<1<<n;y++){
    pairCases++;const d=pop(x^y),minE=Array(n+1).fill(Infinity);let unrestricted=false;
    for(const r of read){
      let z=0,p=0,q=0;for(const [i,b] of r.entries()){
        if(b===2)z++;else{p+=+(b!==((x>>i)&1));q+=+(b!==((y>>i)&1))}
      }
      minE[z]=Math.min(minE[z],Math.max(p,q));unrestricted||=p===0&&q===0;
    }
    if(!unrestricted)throw Error('two-option common reply missing');
    unrestrictedTwoCandidateCommonReplies++;
    let running=Infinity;
    for(let s=0;s<=n;s++){running=Math.min(running,minE[s]);thresholdChecks++;
      if(running!==Math.ceil(Math.max(0,d-s)/2))throw Error('reported list/noise threshold');
    }
 }
}
function product(x){
 let r=[[]];for(const z of x)r=r.flatMap(y=>z.map(q=>[...y,q]));return r;
}
function h(a,b){return sum(a.map((x,i)=>+(x!==b[i])))}
function dist(A,B){return Math.min(...A.flatMap(a=>B.map(b=>h(a,b))))}
let seed=0x7e407213;
const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>12)%n};
let setChecks=0, disjointSupportsObserved=0;
function opts(){const q=1+rand(7);return [0,1,2].filter(i=>q&(1<<i));}
for(let t=0;t<400;t++){
 const n=1+rand(4),A=Array.from({length:n},opts),B=Array.from({length:n},opts);
 const d=sum(A.map((x,i)=>+!x.some(y=>B[i].includes(y))));
 if(dist(product(A),product(B))!==d)throw Error('independent product support distance');
 disjointSupportsObserved+=d;setChecks++;
}
const C561={unrestrictedPairCasesWithSharedReply:unrestrictedTwoCandidateCommonReplies};
const C562={artificialCodewordPairs:pairCases,erasureBudgetThresholdChecks:thresholdChecks,condition:'distance > s + 2e'};
const C563={independentProductSupportCases:setChecks,totalDisjointCoordinateSupports:disjointSupportsObserved,
 candidateDistance:'number of coordinates with disjoint admitted supports'};
const C564={sameOneCoordinateMarginalsButDifferentJointSupportFixture:
 {marginalGapCount:0,actualDistanceOfCorrelatedJointReplyFamilies:dist([[0,0],[1,1]],[[0,1],[1,0]])}};
console.log(JSON.stringify({C561,C562,C563,C564,onlyArtificialFixtures:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

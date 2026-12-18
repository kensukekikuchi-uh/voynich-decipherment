'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs AUDITED_C404_C406_C407_EXPECTED');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='0313da394f5e710119ec7fa424cc8862ed1e457cece94e31c69d9ae7e95b054e')throw Error('different prior aggregate bytes');
const {c404,c406}=JSON.parse(b.toString('utf8'));
const M=BigInt(c406.nonoverlapPairs),V=BigInt(c406.variantPairs);
if(M!==1525966n||V!==36n||c406.exactPairs!==1)throw Error('different eligible comparison pair universe');
const gcd=(a,b)=>b?gcd(b,a%b):a;
const frac=(a,b)=>{const g=gcd(a,b);return [String(a/g),String(b/g)];};
function budget(n){
 const m=BigInt(n);
 if(m<0n||m>M||M-m<V)throw Error('out of the audited pair-budget range');
 let den=1n,miss=1n;
 for(let j=0n;j<V;j++){den*=M-j;miss*=M-m-j;}
 return {selectedPositionPairs:n,exactRepeatDetection:frac(m,M),anyVariantDetection:frac(den-miss,den),
   exactRepeatDetectionPercent:(100*Number(m)/Number(M)).toFixed(9),
   anyVariantDetectionPercent:(100*Number(den-miss)/Number(den)).toFixed(9)};
}
const arms={};
for(const [notation,v] of Object.entries(c404.branches)){
 arms[notation]={};
 for(const [side,r] of Object.entries(v.edition)){
   const g=r.strata,x=g.sameDisjoint.all,y=x+g.near.all+g.far.all;
   if(y!==r.windows*(r.windows-1)/2-g.sameOverlap.all)throw Error('inconsistent pair strata');
   arms[notation][side]={samePNumberDisjointBudget:budget(x),allPExceptSameFragmentOverlapBudget:budget(y)};
 }
}
console.log(JSON.stringify({c457:{referenceEligiblePairs:Number(M),referenceExactPairs:1,referenceVariantPairs:Number(V),arms,
 syntheticPairSamplingOnly:true,forecastsManuscriptDetection:false},originalDataRead:false}));

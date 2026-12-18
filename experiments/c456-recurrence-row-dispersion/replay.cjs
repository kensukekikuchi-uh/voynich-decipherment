'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs AUDITED_C404_C406_C407_EXPECTED');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='0313da394f5e710119ec7fa424cc8862ed1e457cece94e31c69d9ae7e95b054e')throw Error('different prior aggregate bytes');
const {c404}=JSON.parse(b.toString('utf8'));
const C=x=>x*(x-1)/2;
function balancedMinimum(total,maxRows){
 if(!total)return 0;
 if(maxRows<1)return Infinity;
 const k=Math.min(total,maxRows),q=Math.floor(total/k),r=total%k;
 return (k-r)*C(q)+r*C(q+1);
}
function matchedAbstractWeights(W,B,R){
 // dp[k][w] has bit p set iff k nonempty abstract rows can hold w windows and p same-row pairs.
 const mask=(1n<<BigInt(B+1))-1n;
 const dp=Array.from({length:R+1},()=>Array(W+1).fill(0n));dp[0][0]=1n;
 for(let k=1;k<=R;k++)for(let w=k;w<=W;w++){
   let v=0n;
   for(let m=1;m<=w-k+1&&C(m)<=B;m++)v|=dp[k-1][w-m]<<BigInt(C(m));
   dp[k][w]=v&mask;
 }
 const has=(bits,p)=>Boolean((bits>>BigInt(p))&1n);
 let minimumRows=0,maximumInARow=0;
 for(let k=1;k<=R;k++)if(has(dp[k][W],B)){minimumRows=k;break;}
 for(let m=1;m<=W&&C(m)<=B;m++)for(let k=0;k<R;k++)
   if(has(dp[k][W-m],B-C(m))){maximumInARow=m;break;}
 return {minimumRows,maximumInARow};
}
const R=c404.commonRows;
if(R!==c404.Hrows||R!==c404.Vrows||R!==46)throw Error('different historical row-number mask');
const output={};
for(const [k,S] of Object.entries(c404.branches)){
 output[k]={};
 for(const [w,A] of Object.entries(S.edition)){
  const W=A.windows,B=A.strata.sameOverlap.all+A.strata.sameDisjoint.all;
  if(!Number.isInteger(W)||!Number.isInteger(B)||W<1||B<0||B>C(W))throw Error('impossible aggregate');
  let lo=1;while(lo<=R&&balancedMinimum(W,lo)>B)lo++;
  const possible=[];for(let m=1;m<=W;m++)if(C(m)+balancedMinimum(W-m,R-1)<=B)possible.push(m);
  const hi=possible.at(-1),a=matchedAbstractWeights(W,B,R);
  if(lo>R||hi===undefined||a.minimumRows!==lo||a.maximumInARow!==hi)throw Error('abstract integer sharpness disagreement');
  output[k][w]={
   eligibleWindows:W,withinPNumberWindowPairs:B,pNumbersAvailable:R,
   nonemptyPNumberLowerBound:lo,eligibleWindowsPerPNumberUpperBound:hi,
   nextSmallerPNumberCountNeedsAtLeastPairs:balancedMinimum(W,lo-1),
   nextLargerSinglePNumberCountNeedsAtLeastPairs:C(hi+1)+balancedMinimum(W-hi-1,R-1),
   bothBoundsAttainedSeparatelyUnderAbstractConstraints:true,
   equalRowConcentrationIndex:[W*W,W+2*B]
  };
 }
}
console.log(JSON.stringify({c456:output,newManuscriptDataRead:false,independentSampleSizesEstimated:false,individualNumbersRecovered:false}));

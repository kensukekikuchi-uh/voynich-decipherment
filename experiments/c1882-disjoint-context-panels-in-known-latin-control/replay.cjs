"use strict";
function run(){
const n=45, rows=[[1,0],[2,1],[4,4],[8,20],[16,36],[32,41]];
function choose(n,k){if(k<0||n<k||n<0)return 0;let a=1;for(let i=1;i<=k;i++)a=a*(n-i+1)/i;return a;}
function count(n,m,k){return k?choose(n-(k-1)*m,k):1;}
function direct(a,m,q){let z=0;function rec(start,left,prev){if(!left){z++;return;}for(let i=start;i<a.length;i++)if(a[i]-prev>m)rec(i+1,left-1,a[i]);}rec(0,q,-1e9);return z;}
const census=rows.map(([m,k])=>({prior:m,full:k,maxDisjointCases:Math.ceil(n/(m+1)),disjointFullCaseCapacityRange:[Math.ceil(k/(m+1)),Math.min(k,Math.ceil(n/(m+1)))],totalDisjointPairs:count(n,m,2),minFullDisjointPairs:count(k,m,2),totalDisjointTriples:count(n,m,3),minFullDisjointTriples:count(k,m,3)}));
let verified=0;
for(let size=1;size<=7;size++)for(let m=0;m<=7;m++)for(let q=1;q<=4;q++){
 const mins=Array.from({length:size+1},()=>Infinity);
 for(let subset=0;subset<1<<size;subset++){const a=[];for(let i=0;i<size;i++)if(subset&(1<<i))a.push(i);mins[a.length]=Math.min(mins[a.length],direct(a,m,q));}
 for(let k=0;k<=size;k++){if(mins[k]!==count(k,m,q))throw Error('minimum');verified++;}
}
const left=Array.from({length:41},(_,i)=>i), interiorOmissions=Array.from({length:45},(_,i)=>i).filter(i=>i<12||i>=16);
return {census,exact32PairSuccessRange:[direct(left,32,2),direct(interiorOmissions,32,2)],smallCountsVerified:verified,independentStatisticalTrialsKnown:false};
}
console.log(JSON.stringify(run()));

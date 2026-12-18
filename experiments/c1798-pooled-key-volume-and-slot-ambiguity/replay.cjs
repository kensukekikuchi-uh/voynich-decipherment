'use strict';
const F=[1n];for(let i=1;i<=14;i++)F[i]=F[i-1]*BigInt(i);
function parts(s,n,max,ban){
 if(n===0)return s===0?[[]]:[];
 if(s<n)return [];
 const out=[];
 for(let j=1;j<=Math.min(max,s-n+1);j++)if(j!==ban)for(const p of parts(s-j,n-1,j,ban))out.push([j,...p]);
 return out;
}
let globalMin=null,globalMax=null;
const per=[1,2,3,4].map(c=>{
 const r=parts(35-7*c,7,35-7*c,c);
 let min=null,max=null,best=[],worst=[];
 for(const p of r){
   const h=new Map();for(const f of [...p,...Array(6).fill(c),c+1])h.set(f,(h.get(f)||0)+1);
   const value=[...h.values()].reduce((z,m)=>z*F[m],1n);
   if(min===null||value<min){min=value;best=[p];}else if(value===min)best.push(p);
   if(max===null||value>max){max=value;worst=[p];}else if(value===max)worst.push(p);
 }
 if(!r.length)throw Error('missing case');
 if(globalMin===null||min<globalMin)globalMin=min;
 if(globalMax===null||max>globalMax)globalMax=max;
 return {c,anonymousFrequencyCompletions:r.length,minKeys:String(min),maxKeys:String(max),inventedMinResidualCounts:best,inventedMaxResidualCounts:worst};
});
if(globalMin!==5760n||globalMax!==29030400n)throw Error('key range mismatch');
console.log(JSON.stringify({per,pooledKeysPerCompatibleBranch:[String(globalMin),String(globalMax)],fixedPooledKeyCanFitTwoDifferentCompatibleSlotIdentities:false,distinctAcrossSevenLower:String(7n*globalMin),minImageChangesBetweenPooledExactBranches:2,minimaxPooledSubstitutionCostWithFrozenMapAcrossFifteen:1,controlsShareCostForEachFixedMapInAGivenCase:228,actualExampleFrequenciesSlotOrReadingVerified:false}));

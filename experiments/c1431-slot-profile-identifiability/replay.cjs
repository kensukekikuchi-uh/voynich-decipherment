'use strict';
function choose(n,k){let v=1;for(let i=1;i<=k;i++)v=v*(n-i+1)/i;return v;}
function signatures(a,k,low=0){
 if(k===0)return [[]];
 const out=[];
 for(let x=low;x<=a;x++)for(const rest of signatures(a,k-1,x))out.push([x,...rest]);
 return out;
}
const h=(x,y)=>x.reduce((n,a,i)=>n+(a!==y[i]),0);
const aVals=[1,2,3,4], kmin=aVals.map(a=>{
 let k=0;while(choose(a+k,k)<7)k++;return k;
});
let c=0;
for(const a of aVals)for(let k=0;k<=9;k++){
 if(signatures(a,k).length!==choose(a+k,k))throw Error('count');
 if(a===1)for(const [i,x] of signatures(a,k).entries())for(const [j,y] of signatures(a,k).entries()){
  if(h(x,y)!==Math.abs(i-j))throw Error('step distance'); c++;
 }
}
const simple=[Array(3).fill(0),Array(3).fill(1),Array(3).fill(2),Array(3).fill(3),Array(3).fill(4)];
if(simple.some((x,i)=>simple.some((y,j)=>i!==j&&h(x,y)!==3)))throw Error('not like capacity example');
const out={
 C1431:{equalFrequencyCandidates:7,possibleFrequencies:aVals,distinctProfilesWithKRetainedCuts:'binomial(a+k,k)',countingMinimumRetainedCutsToDistinguishAll:kmin},
 C1432:{twoOldCasesMinDeleted:6,canKeepAtMost:3,frequencyOneMaximumProfiles:4,oneUnknownFaultMaximumProfilesAtK3ByFrequency:aVals.map(a=>a+1),sameProfileNeedNotIncludeTheChosenCase:true},
 C1433:{frequencyOneRobustCapacity:'floor(k/(s+2e+1))+1',withAllNineCutsAndOneReplacement:4,neededCutsForSevenWithOneKnownErasure:12,neededCutsForSevenWithOneUnknownReplacement:18,syntheticStepComparisons:c},
 C1434:{pairSeparationRequirements:21,minimumSeparationForAssignedFaultBudget:'s+2e+1',anonymousPartitionsSufficeForCountCodeComparison:true,actualWordBagFeasibilityNotEncoded:true},
 C1435:{historicBaselineFrequencyObserved:false,historicBoundaryCountSignaturesObserved:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

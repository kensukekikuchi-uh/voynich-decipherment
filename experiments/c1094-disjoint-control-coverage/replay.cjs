'use strict';
const n=45,w=5,span=n+w-1,positive=10;
const near=(i,j)=>Math.abs(i-j)<w;
const all=Array.from({length:n},(_,i)=>i);
const phases=Array.from({length:w},(_,p)=>all.filter(x=>x%w===p));
function capacity(i,j){
 const g=[i,j-i-w,n-1-j];
 if(g.some(x=>x<0))throw Error('not disjoint');
 return 2+g.reduce((a,x)=>a+Math.floor(x/w),0);
}
let pairs=0,min=Infinity,max=0;
for(let i=0;i<n;i++)for(let j=i+w;j<n;j++){
 const m=capacity(i,j);pairs++;min=Math.min(min,m);max=Math.max(max,m);
}
const toyNoNineTarget=4, toyNoNinePositive=all.filter(x=>x%w!==4).slice(0,positive);
const x=20,P=[16,17,18,19,21,22,23,24,1,2];
const far=P.filter(i=>!near(i,x));
const schedulesWithX=[];function rec(aa,start){
 if(aa.length===9){if(aa.includes(toyNoNineTarget))schedulesWithX.push(aa);return}
 for(let i=start;i<=n-1-(8-aa.length)*w;i++)rec(aa.concat(i),i+w);
}
rec([],0);
if(schedulesWithX.length!==1||schedulesWithX.some(z=>z.some(x=>toyNoNinePositive.includes(x))))throw Error('example nine');
if(far.length!==2||!near(far[0],far[1]))throw Error('two-positive case');
const P2=[21,22,23,24,26,27,28,29,31,32];
const extremes=[P2[0],P2.at(-1)];
const fallback=(phase,pos,mask)=>phase.some(x=>mask.includes(x))?phase:[...phase.filter(i=>!near(i,pos)),pos];
const extremeLayouts=phases.flatMap(t=>extremes.map(p=>fallback(t,p,P2)));
if(extremeLayouts.filter(z=>z.includes(x)).length!==1)throw Error("extreme exposure worst case");
let minToy=Infinity,maxToy=0,undetected=0,total=0;
for(const phase of phases)for(const p of P){
 const ans=phase.some(x=>P.includes(x))?phase:[...phase.filter(i=>!near(i,p)),p];
 minToy=Math.min(minToy,ans.length);maxToy=Math.max(maxToy,ans.length);
 if(!ans.some(x=>P.includes(x))||ans.some((x,i)=>ans.slice(i+1).some(y=>near(x,y))))throw Error('fallback');
 if(!ans.includes(x))undetected++;
 total++;
}
const out={
 C1094:{sameFixedControl:true,consecutiveHeldTargets:n,spannedHeadingPositions:span,independentlyTaggedTruthExposed:positive,onlyAvailabilityFlagsNotTruthSpellingsUsedInSelection:true,actualExposureMaskKnown:false},
 C1095:{compatiblePairExtensionRange:[min,max],syntheticCompatibleIndexPairsChecked:pairs,minPositiveTargetsNotOverlappingAnyOneUnexposed:positive-2*(w-1),eightDisjointCanIncludeAnArbitraryUnexposedIndexAndOneExposed:true,nineDoesNotGuaranteeThis:true,syntheticUniqueNineWithoutExposureAtIndex:toyNoNineTarget},
 C1096:{twoExposedAlongWithEveryPrescribedUnexposedNotGuaranteed:true,artificialUnexposedUnderTest:x,syntheticOnlyCompatiblePositiveIndices:far},
 C1097:{fallback:'draw a residue uniformly, then if no exposure replace overlapping windows using a predeclared exposure draw',minCount:8,maxCount:9,includesAtLeastOneExposed:true,minInclusionGuaranteeWithUniformAllExposures:[1,25],minInclusionGuaranteeWithUniformTwoExtremeExposures:[1,10],notAnOptimalityClaim:true,artificialWorstProbabilityIsAttained:true},
 C1098:{syntheticFallbackChoices:total,syntheticChoicesWithoutX:undetected,syntheticCountRange:[minToy,maxToy],syntheticExtremeChoices:extremeLayouts.length,syntheticExtremeChoicesContainingX:extremeLayouts.filter(z=>z.includes(x)).length,actualControlSampled:false},
 C1099:{exposureFlagsMustBeRegisteredIndependentlyAndFrozen:true,notEvidenceAboutUnknownLanguage:true,falseAnswerLocationOrOriginalDataRead:false,independentlyVerifiedManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

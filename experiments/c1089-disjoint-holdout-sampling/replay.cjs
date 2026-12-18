'use strict';
const n=45,width=5,k=9;
const bounds=[1,3], layout=[];
function rec(a,i){
 if(a.length===k){layout.push(a);return;}
 for(let j=i;j<=n-1-(k-a.length-1)*width;j++)rec(a.concat(j),j+width);
}
rec([],0);
const masks=Array(n).fill(0n);
for(const [i,a]of layout.entries())for(const j of a)masks[j]|=1n<<BigInt(i);
function pop(x){let n=0;for(;x;x&=x-1n)n++;return n}
const included=masks.map(pop);
function scope(m){
 let min=Infinity,max=0,B,A;
 function trial(list,i,used){
  if(list.length===m){const h=pop(used);if(h<min){min=h;A=list}if(h>max){max=h;B=list}return}
  for(let j=i;j<n;j++)trial(list.concat(j),j+1,used|masks[j]);
 }
 trial([],0,0n);
 return {m,hitLayoutsMinimum:min,hitLayoutsMaximum:max,anonymousInputPositionsForMinimum:A,anonymousInputPositionsForMaximum:B};
}
const classes=Array.from({length:width},(_,m)=>Array.from({length:n},(_,i)=>i).filter(i=>i%width===m));
const output={
 C1089:{oldBlockedTrialDesign:{consecutive:n,blockWidth:width,maxDisjoint:k},newStrictFalseSingletonBounds:bounds,fixedEqualPhaseLayouts:classes.map(x=>x.length),zeroFalseSingletonPhaseCount:[width-bounds[1],width-1],zeroWrongOnlyPhaseCount:[1,4],minimumTrueExposuresSomePhase:2,minimumPhasesWithAnExposure:2},
 C1090:{fullMaxLayoutCount:layout.length,marginalCountByAnonymousIndex:included,uniformMaxLayoutMinMarginal:Math.min(...included),uniformMaxLayoutMaxMarginal:Math.max(...included),eachFixedPhaseLayoutHasExactlyNineDistinctHeldTargets:true},
 C1091:{uniformFullMaxLayoutHitEnvelope:[1,2,3].map(scope),finiteRandomizationNotHistoricalErrorProbability:true,actualHitCountKnown:false},
 C1092:{balancedPhaseTargetInclusion:[1,5],maximinOverAnyDistributionOnNineTargets:[1,5],unifPhaseZeroFalseSingletonChanceRange:[[2,5],[4,5]],noIndependenceBetweenPhases:true},
 C1093:{noLinePositionOrFalseQueryIDRead:true,sameEditionAndDictionaryShared:true,notProofOfTransferOrOriginalLanguage:true,manuscriptReadingsConfirmed:0}
};
process.stdout.write(JSON.stringify(output)+'\n');

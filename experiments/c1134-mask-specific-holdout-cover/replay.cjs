'use strict';
const P=[21,22,23,24,26,27,28,29,31,32], cover=[[4,9,14,19,24,30,35,40],[0,5,10,15,20,26,36,41],[1,6,11,16,25,31,37,42],[3,8,13,18,23,33,38,43],[2,7,12,17,22,34,39,44]];
const isP=new Set(P), un=Array.from({length:45},(_,i)=>i).filter(i=>!isP.has(i)), chosen=Array(45).fill(0);
for(const row of cover){
 if(row.length!==8||row.filter(i=>isP.has(i)).length!==1||row.some((x,i)=>i>0&&x-row[i-1]<5))throw Error('bad construction');
 for(const x of row)chosen[x]++;
}
if(un.some(i=>chosen[i]!==1))throw Error('not an exact cover of unexposed targets');
let any=0,one=0,total=0;
function rec(n,start,p){
 if(n===8){total++;if(p)any++;if(p===1)one++;return}
 for(let i=start;i<=44-(7-n)*5;i++)rec(n+1,i+5,p+Number(isP.has(i)));
}
rec(0,0,0);
const phases=Array.from({length:5},(_,r)=>Array.from({length:45},(_,i)=>i).filter(i=>i%5===r));
const two=[P.at(0),P.at(-1)];
const fallback=phases.flatMap(S=>two.map(x=>S.some(i=>isP.has(i))?S:[...S.filter(i=>Math.abs(x-i)>=5),x]));
const out={
 C1134:{fixedGeometry:[45,5,8],exposureCount:10,unexposedCount:35,exposureMasksMustBeFrozenSeparateFromOutcomes:true},
 C1135:{optimization:'maximize minimum eligible-unexposed position inclusion over distributions on allowed layouts',allLayoutsNumberBeforeExposureConstraint:total,universalUpperBoundForExactlyEight:[1,5],attainingUpperBoundImpliesExactlyOneExposedOnEveryPositiveWeightLayout:true,reciprocalFractionalCoverForm:true},
 C1136:{oneArtificialExposureMask:P,countOfArtificialLayoutsWithAnyExposure:any,countWithExactlyOneExposure:one,noHistoricalMasksRead:true},
 C1137:{witnessLayouts:cover,allArtificialUnexposedPositionsCoveredExactlyOnce:true,uniformWitnessAchievesUpperBound:[1,5],sameMaskPriorFallbackExample:{anonymousTarget:20,numerator:fallback.filter(x=>x.includes(20)).length,denominator:fallback.length}},
 C1138:{universalAttainabilityNotEstablished:true,appliesOnlyToThisControlSamplingDesign:true,actualCorrectnessAndManuscriptReadingsScored:false,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

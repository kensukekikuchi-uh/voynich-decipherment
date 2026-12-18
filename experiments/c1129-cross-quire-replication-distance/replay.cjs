'use strict';
const span=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
const cases=[
 {p:2,h:2,x:[[4,4],[4,4]]},
 {p:3,h:4,x:[[1,3],[2,2]]},
 {p:3,h:4,x:[[1,1],[1,1],[1,1]]},
 {p:3,h:4,x:[[1,5],[1,5]]},
 {p:4,h:3,x:[[6,4]]},
 {p:3,h:3,x:[]},
 {p:6,h:1,x:[[7,7]]}
];
function formula(d){return Math.min(d.p,d.h,d.x.reduce((n,[a,b])=>n+Math.min(a,b),0));}
function exactSynthetic(d){
 let least=Infinity;
 for(const q of span(-1,1))for(const ap of span(-2,2))for(const ah of span(-2,2))if(ap!==ah)for(const j0 of span(-2,2)){
  let loss=Number(ap+q+j0!==0)*d.p+Number(ah+j0!==0)*d.h;
  for(const [a,b] of d.x){
   let local=Infinity;
   for(const j of span(-1,1))local=Math.min(local,Number(q+j!==0)*a+Number(j!==0)*b);
   loss+=local;
  }
  least=Math.min(least,loss);
 }
 return least;
}
let casesChecked=0;
for(const p of span(1,4))for(const h of span(1,4))for(const m of span(0,3))for(const a of span(0,4))for(const b of span(0,4)){
 const d={p,h,x:Array.from({length:m},(_,i)=>[a,(b+i)%5])};
 if(formula(d)!==exactSynthetic(d))throw Error('artificial replicated calibration');
 casesChecked++;
}
const outcome=cases.map(d=>({targetCounts:[d.p,d.h],calibrationPairSizes:d.x,exactDistance:formula(d),unknownOneFaceRobust:formula(d)>=3}));
const out={
 C1129:{localDesign:'two quires; target P,H in same joint hand-Currier group identity j0, face-disjoint matched X pairs in other distinct joint categories',nuisance:'quire effect plus freely separate joint hand-Currier effects',model:'exact face replication conditional on group means'},
 C1130:{exactDistance:'min(nP,nH,sum across distinct calibrations of min(nX1,nX2))',bothTargetCountsAndCalibrationSumNeedAtLeast3ForUniformOneUnknownFaceError:true,noCalibrationDiscriminatingInformationMeansDistanceZero:true,syntheticIntegerChecks:casesChecked},
 C1131:{illustrativeOutcomes:outcome,ifCalibrationCategoriesRepeatCombineDisjointFaceCountsPerSideBeforeTakingMinimum:true,deduplicatePhysicalFacesBeforeAnyDistanceCalculation:true},
 C1132:{oldTrainingRuleAtLeastTwoFacesOfEachClassAcrossTraining:true,oldRuleDoesNotEstablishThreeInEachTargetGroupNorCalibration:true,realGroupMembershipsAndScalarFeaturesKnown:false},
 C1133:{fullAdditionalDesignCanIncreaseLocalLowerBound:true,notBoundForUntrackedSharedFaceDependence:true,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

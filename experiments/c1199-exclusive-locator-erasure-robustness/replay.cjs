'use strict';
const x={ownExact:43,response:10,abstain:33,exclusiveIncidence:17};
function packing(starts) {
 let n=0,end=-1;
 for(const s of starts)if(s>end){n++;end=s+2;}
 return n;
}
function* parts(total,k,min=1){
 if(!k){if(!total)yield [];return;}
 for(let j=min;j*k<=total;j++)for(const p of parts(total-j,k-1,j))yield [j,...p];
}
// For an abstract heading with e interval starts, choose p groups at separated
// coordinates. If e <= 3p, each group contains <=3 consecutive starts sharing
// an endpoint. Groups of up to three realize the minimum packing of ceil(e/3).
function* options(e){
 for(let p=Math.ceil(e/3);p<=e;p++){
  let remain=e;const spans=[];
  for(let j=0;j<p;j++){
   const q=Math.min(3,remain-(p-j-1));remain-=q;
   for(let k=0;k<q;k++)spans.push(j*6+k);
  }
  if(remain!==0||packing(spans)!==p)throw Error('pack witness');
  yield p;
 }
}
const observed=[];
for(let r=1;r<=x.exclusiveIncidence-x.response+1;r++){
 const counts=new Set();
 for(const P of parts(x.exclusiveIncidence,x.response)){
  let sums=new Set([0]);
  for(const a of P)sums=new Set([...sums].flatMap(q=>[...options(a)].map(b=>q+(b>r?1:0))));
  for(const q of sums)counts.add(q);
 }
 observed.push({erasures:r,abstractAchievableRobustHeadingCounts:[...counts].sort((a,b)=>a-b),marginalUpperBound:Math.floor((x.exclusiveIncidence-x.response)/r)});
}
if(observed.some(o=>o.abstractAchievableRobustHeadingCounts.join()!==Array.from({length:o.marginalUpperBound+1},(_,i)=>i).join()))throw Error('bounds not sharp for abstract interval margins');
// Each nonincreasing curve with sum at most 7 is realized by the packing
// tail counts of ten positive packing numbers with sum <= 17.
const allCurves=new Set();
for(let k=x.response;k<=x.exclusiveIncidence;k++)for(const P of parts(k,x.response)){
 const v=Array.from({length:7},(_,j)=>P.filter(p=>p>j+1).length);
 const remainder=x.exclusiveIncidence-k;
 if(remainder>k||v.reduce((s,a)=>s+a,0)!==k-x.response)throw Error('simultaneous curves');
 allCurves.add(v.join());
}
const out={
 C1199:{fixedKnownLatinCohort:x,unreadablePositionDeletesCrossingTrigramsWithoutCreatingHits:true,allRetainedExclusiveHitsStillCorrect:true},
 C1200:{oneDeletionRobustIffExtremeStartDistanceAtLeast:3,rDeletionRobustIffDisjointIntervalsAtLeastRPlusOne:true},
 C1201:{headingCountRobustToOneBounds:[0,7],atLeastSingleIncidenceAndThusVulnerable:3},
 C1202:{marginRanges:observed},
 C1203:{rAtLeastEightRobustHeadingCount:0,simultaneousCurvesNonincreasing:true,positiveErasureRobustHeadingCountSumUpperBound:7,achievableAbstractSimultaneousCurveCount:allCurves.size,sharpnessOnlyForAbstractIntervalLayouts:true,historicalHeadingPositionsMatched:false},
 C1204:{observedPackingHistogramAvailable:false,initialAbstentionsShouldBeReportedSeparately:true,independentManuscriptReadings:0,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

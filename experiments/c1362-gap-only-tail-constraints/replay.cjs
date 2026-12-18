'use strict';
// Array order: all placements, gap passes at min1/cap12, min1/wide,
// min2/cap12, min2/wide, full equality at min1/cap12, min1/wide,
// guaranteed distinct narrow-spacing full-wide placements which pass
// both gap bounds and fail full equality at min1/cap12.
const source={A:[6435,150,2686,112,704,2,298,3],B:[1050,64,558,43,115,1,62,2]};
const caps={}, stats={}, extra={};
for(const [k,[all,B,W,D,C,K,F,L]] of Object.entries(source)){
 const cs=[D,B-D,C-D,W-B-C+D];
 function solve(L){
 let ranges=null,states=0;
 const extend=(o)=>{
  if(!ranges)ranges=Object.fromEntries(Object.keys(o).map(n=>[n,[o[n],o[n]]]));
  else for (const [n,c] of Object.entries(o)){ranges[n][0]=Math.min(ranges[n][0],c);ranges[n][1]=Math.max(ranges[n][1],c);}
 };
 for(let n=0;n<=cs[0];n++)for(let s=0;s<=cs[1];s++){
   const a=F-n-s,loT=Math.max(0,a-cs[3]),hiT=Math.min(cs[2],a),loY=Math.max(0,K-s),hiY=Math.min(K,n-L);
   if(loT>hiT||loY>hiY)continue;
   states+=(hiT-loT+1)*(hiY-loY+1);
   for(const t of [loT,hiT])for(const y of [loY,hiY]){
    const b=a-t; extend({neither:n,shortOnly:s,longOnly:t,both:b,short:s+b,long:t+b,either:s+t+b,shortBeyondGap:n+t,longBeyondGap:n+s-K,bothBeyondGap:n-y});
   }
 }
 return {feasibleAggregateTables:states,wideEqualitySurvivors:F,cappedEqualitySurvivors:K,narrowSpacingAlreadyKnown:L,ranges};
 }
 caps[k]={gapWide:W,gapWideExcluded:all-W,theFourClasses:cs};
 stats[k]=solve(L); extra[k]=solve(L+1);
 }
 function linked(min,max){
  for(let z=1;z<=4;z++)if([4-z,15-z,z].every(w=>min<=w&&w<=max))return true;
  return false;
 }
const out={
 C1362:{gapOnlyCommonSet:'min2 cap12 = min1 cap12 intersect min2 wide',scope:'same fixed placements and interval regime, independent integer gap pieces'},
 C1363:caps,
 C1364:Object.fromEntries(Object.entries(stats).map(([k,v])=>[k,{wideEqualitySurvivors:v.wideEqualitySurvivors,closedRanges:['short','long','either','both'].map(n=>v.ranges[n])}])),
 C1365:Object.fromEntries(Object.entries(stats).map(([k,v])=>[k,{capped:v.cappedEqualitySurvivors,lowSpacing:v.narrowSpacingAlreadyKnown,closedRanges:['shortBeyondGap','longBeyondGap','bothBeyondGap'].map(n=>v.ranges[n])}])),
 C1366:stats,
 C1367:{linkedFeasibilityCounterexample:[linked(1,12),linked(2,Infinity),linked(2,12)],ifSpacingSetsDisjoint:extra,targetGapPositionsKnown:false,atomAssignmentsKnown:false,unrestrictedEqualityCappedChoiceNotPhysical:true,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

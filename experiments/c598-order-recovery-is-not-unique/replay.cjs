'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60","6595554322dbbf889b51267d868a10cdeea521c1f33daef61aab64f01a1f77f2"];
if(process.argv.length!==4)throw Error('pass C247–248 archive output and replay');
const old=JSON.parse(process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong prior package');return b.toString('utf8')})[0]);
const [[E,S], gains, lostUnique]=old[1][0];
const [[oddE,oddS]]=old[1][1], [[evenE,evenS]]=old[1][2];
if(E.some((n,i)=>n!==oddE[i]+evenE[i])||S.some((n,i)=>n!==oddS[i]+evenS[i]))throw Error('different subgroup margins');
const sum=a=>a.reduce((x,y)=>x+y,0), N=sum(E.slice(0,4));
if(N!==77||N!==sum(S.slice(0,4)))throw Error('different chapter cohorts');
const C598={}, C599={};
for(const [rule,a] of [['E',E],['S',S]]){
 const truth=a[0]+a[1], wrongQueries=a[1]+a[2], M=a[4], miss=N-truth;
 if(wrongQueries<=1||M<=wrongQueries||truth<=wrongQueries)throw Error('different index stability regime');
 const odd=rule==='E'?oddE:oddS, even=rule==='E'?evenE:evenS;
 if(rule==='E'&&even[2]!==0)throw Error('missed even source for off-diagonal hits');
 const count=rule==='E'?miss:a[3], shifts=count-1, upperPairInRotations=rule==='E'?(odd[4]-odd[1]):0;
 const safeExtra=rule==='S'&&odd[2]*a[3]>odd[4]-odd[1]?1:0;
 const tiedExtraCycles=safeExtra?Array.from({length:a[3]-1},(_,i)=>i+1).reduce((x,y)=>x*y,1):0;
 C598[rule]={indexedPositions:N,exactIndexedOwnChapterHitScore:truth,
  scoreUpperBoundForAnyFixedPointFreeAssignment:wrongQueries,
  guaranteedGapAgainstEveryFixedPointFreeAssignment:truth-wrongQueries,
  ownOnlyQueryPositionsNecessaryToFixToTieOrExceedOwnChapterScoreAtLeast:truth-wrongQueries,
  allOwnOnlyQueryPositions:a[0],
  simultaneousChangedPositionsWithSameTotalScoreExistAtLeast:count+safeExtra,
  guaranteedZeroGainCyclicRotationsOfTheOriginalSubsetAtLeast:Math.max(0,shifts-upperPairInRotations),
  guaranteedExtraCyclesMovingOneAdditionalPositionAtLeast:tiedExtraCycles};
 C599[rule]={knownAggregateForWrongQueryTargetPairs:M,
   maximumScoreOverEveryFixedPointFreeAssignmentFallsIn:[2,wrongQueries],
   anyTwoDistinctRowsAndColumnsWithOffDiagonalHitsCanBeCompleted:true,
   countsOnlyLocationHitsNotBiologicalReferents:true};
}
// C600: preserve the separate state for true/other admitted chapter.
const newUnique=S[0]-E[0]+lostUnique;
const newComp=gains-newUnique;
if(E[0]-lostUnique+newUnique!==S[0]||S[3]>E[3]||newUnique!==15||newComp!==9)throw Error('different transition margins');
const feasible=[];
for(let k=0;k<=E[2];k++){
 const rows=[
  [E[0]-lostUnique,lostUnique,0,0],
  [0,E[1],0,0],
  [0,k,E[2]-k,0],
  [newUnique,newComp-k,S[2]-(E[2]-k),S[3]]
 ];
 if(rows.flat().some(x=>x<0)||String(rows.map(sum))!==String(E.slice(0,4))||
   String([0,1,2,3].map(j=>sum(rows.map(r=>r[j]))))!==String(S.slice(0,4)))continue;
 // A witness for the wrong-hit multiplicity: one old off-diagonal pair per old wrong row,
 // one newly added per newly wrong row, and the remaining required additions on distinct
 // as-yet-unused wrong targets. Each affected query has 76 different wrong target slots.
 const oldR=E[1]+E[2], newR=S[1]+S[2], newWrong=newR-oldR;
 if(E[4]<oldR||S[4]-E[4]<newWrong||E[4]-oldR>75||
    S[4]-E[4]-newWrong>75-(E[4]-oldR))throw Error('wrong pair multiplicity completion not assured');
 const subs=[[oddE,oddS,k,old[1][1][1],old[1][1][2]],[evenE,evenS,0,old[1][2][1],old[1][2][2]]].map(([x,y,s,g,l])=>{
  const a=y[0]-x[0]+l, p=g-a;
  const tab=[[x[0]-l,l,0,0],[0,x[1],0,0],[0,s,x[2]-s,0],[a,p-s,y[2]-(x[2]-s),y[3]]];
  if(tab.flat().some(z=>z<0)||String(tab.map(sum))!==String(x.slice(0,4))||
   String([0,1,2,3].map(j=>sum(tab.map(row=>row[j]))))!==String(y.slice(0,4)))throw Error('subgroup state incompatibility');
  const oldWrong=x[1]+x[2], newWrong=y[1]+y[2], surplus=x[4]-oldWrong, newSurplus=y[4]-x[4]-(newWrong-oldWrong);
  if(surplus<0||newSurplus<0||surplus+newSurplus>75)throw Error('subgroup wrong-pair completion failed');
  return tab[3];
 });
 feasible.push({oldOtherOnlyNewlyGetsOwn:k,oldNoResultsTo:[...rows[3]],oldNoResultsOddTo:subs[0],oldNoResultsEvenTo:subs[1],allTransitions:rows});
}
const C600={states:['only-own','own-and-other','only-other','no-results'],
 exactMarginals:E,relaxedMarginals:S,compatibleAnonymousTransitions:feasible,
 wrongOnlyNetGrowth:S[2]-E[2],newWrongOnlyFromPreviouslyNoHits:[1,3],
 correctedPreviouslyWrongOnly:[0,2],actualQueryIdentitiesUnverified:true};
console.log(JSON.stringify({C598,C599,C600,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

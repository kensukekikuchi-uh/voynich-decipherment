'use strict';
const rosters=[
 {object:[0,0,1,1],operation:[0,1,0,1]},
 {object:[0,1,1,0],operation:[0,0,1,1]}
];
function matching(A){
 let best=0;
 function dfs(i,mask,n){
  if(i===A.length){best=Math.max(best,n);return}
  dfs(i+1,mask,n);
  for(let j=0;j<A[i].length;j++)if(!(mask>>j&1))dfs(i+1,mask|(1<<j),n+A[i][j]);
 }
 dfs(0,0,0);return best;
}
function distance(a,b){
 const lhs=[...new Set(a)],rhs=[...new Set(b)];
 return a.length-matching(lhs.map(x=>rhs.map(y=>a.reduce((n,c,i)=>n+ +(c===x&&b[i]===y),0))));
}
function matrices(r=1){
 const repeats=a=>a.flatMap(v=>Array(r).fill(v));
 return rosters.map(a=>rosters.map(b=>distance(repeats(a.object),repeats(b.operation))));
}
const one=matrices(),two=matrices(2);
if(one.map(x=>x.join()).join(';')!=='2,0;2,2'||two.map(x=>x.join()).join(';')!=='4,0;4,4')throw Error('artificial roster construction');
const objectBit=rosters.map(x=>x.object[0]===x.object[1]);
const operationBit=rosters.map(x=>x.operation[0]===x.operation[1]);
const out={
 C1224:{oneCommonRegisteredPositionCohortRequired:true,allowedRostersNeedIndependentGeometry:true,rostersCannotBeChosenUsingCandidateWords:true},
 C1225:{nearestFamilyDistanceUnderUnresolvedRosters:'min over all (object roster, operation roster) pairs',diagonalOnlyFitConditionalOnKnownRoster:true},
 C1226:{syntheticUnrepeatedMatrix:one,knownRosterEachDistance:2,unresolvedCrossMinimumDistance:0,syntheticRepeatedMatrix:two,knownRepeatedRosterEachDistance:4,unresolvedRepeatedRosterMinimumDistance:0},
 C1227:{selectiveRepairScoreMinimizesWithinEachFamilyAcrossOwnAllowedRosters:true,necessaryAndSufficientRobustCondition:'cross minimum > label erasures + 2 * label substitutions',ifEitherRolePartitionIdenticalAcrossRostersDiagonalSuffices:true},
 C1228:{syntheticIndependentSameObjectBitForFirstTwoPositions:objectBit,syntheticIndependentSameOperationBitForFirstTwoPositions:operationBit,oneEitherBitResolvesRosterInToy:true},
 C1229:{artificialRolesOnly:true,historicalGeometryOrRoleScores:0,actualManuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

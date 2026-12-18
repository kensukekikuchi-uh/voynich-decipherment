'use strict';
const perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]].map(row=>row.reduce((z,j,i)=>z|(1<<(i*3+j)),0));
const G=[413,427], both=G[0]&G[1], maxFamily=g=>perms.filter(m=>(m&g)===m);
const [A,B]=G.map(maxFamily);
const pc=v=>{let n=0;for(;v;v&=v-1)n++;return n;};
function least(d){
 let best=Infinity,number=0;
 for(let probe=0;probe<512;probe++)if(A.every(x=>B.every(y=>pc((x^y)&probe)>=d))){
  const n=pc(probe);if(n<best){best=n;number=0;}if(n===best)number++;
 }
 return [best,number];
}
const size=g=>{
 let best=0;
 for(let m=g;;m=(m-1)&g){
  let rows=0,cols=0,ok=true;
  for(let i=0;i<9;i++)if(m>>i&1){const r=1<<(i/3|0),c=1<<(i%3);if((rows&r)||(cols&c)){ok=false;break;}rows|=r;cols|=c;}
  if(ok)best=Math.max(best,pc(m));
  if(m===0)break;
 }
 return best;
};
const q=[3,7],codes=L=>L.map(m=>q.map(i=>m>>i&1));
const out={
 C1466:{sharedMaximumIffIntersectionGraphAttainsM:true,singleBinaryUniversalSeparator:'forced in one graph and impossible in the other',survivesSharedAssignmentEvenWithAllCells:true},
 C1467:{syntheticGraphs:G,fullMaximaPerGraph:[A.length,B.length],commonGraphMaximum:size(both),exampleProbes:q,answerCodes:[codes(A),codes(B)]},
 C1468:{orderedDistanceTargets:[1,2,3],minimumDistinctCells:[1,2,3].map(d=>least(d)[0]),countsOfOptimalProbeSubsets:[1,2,3].map(d=>least(d)[1]),syntheticOnly:true},
 C1469:{oldVtoUWhenSamePartitionAndMaximum:true,smallerGraphMaximaAllAvailableInLarger:true,universallySeparatesThoseModelsByPairsAlone:false},
 C1470:{fixedCohortReferenceIdentitiesActuallyVerified:false,goldWithinEitherModelEstablished:false,manuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

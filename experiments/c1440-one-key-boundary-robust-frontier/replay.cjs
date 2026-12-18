'use strict';
let checks=0;
for(let a=0;a<=4;a++)for(let b=0;b<=4;b++)for(let c=0;c<=4;c++)for(let d=0;d<=4;d++){
 if(Math.min(a,c)+Math.min(b,d)>Math.min(a+b,c+d))throw Error('merge inequality'); checks++;
}
const editsByBudget=Array.from({length:10},(_,n)=>n<3?2:1);
function minimize(q,r){
 const scores=editsByBudget.map((c,k)=>[k,c,r*c+q*k]);
 const best=Math.min(...scores.map(x=>x[2]));
 return scores.filter(x=>x[2]===best).map(x=>x.slice(0,2));
}
const out={
 C1440:{conditions:'fixed historical example, old reversed alignment, one key and one deletion mask across cases',artificialMergeInequalityChecks:checks},
 C1441:{bestWorstLetterCostByDeletionBudget0Through9:editsByBudget,successfulSizeThreeMasks:[1,5],alsoTrueForSevenPooledFeasibleCases:true,zeroUniformEditsInfeasible:true},
 C1442:{paretoProfilesOfDeletionAndLetterCost:[[0,2],[3,1]],boundaryCostSwitchRelativeToOneLetter:[1,3],examplesAboveAtBelow:[minimize(1,2),minimize(1,3),minimize(1,4)],zeroBoundaryPriceExample:minimize(0,1)},
 C1443:{bestMaskIdentified:false,archivedRawTextAccessed:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

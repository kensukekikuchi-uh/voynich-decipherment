'use strict';
const tPairs=[[1,1],[1,2],[1,3],[2,1],[2,2],[3,1]];
const p=[];
for(const [a,h] of tPairs)for(let ma=1;ma<=a;ma++)for(let mh=1;mh<=h;mh++)p.push({t:[a,h],m:[ma,mh],cycleStatus:Math.min(ma,mh),contrasts:ma+mh});
const pairs=[...new Set(p.map(z=>z.cycleStatus+':'+z.contrasts))].sort().map(k=>k.split(':').map(Number));
let cellsChecked=0;
for(const [a,h] of tPairs)for(let H1=1;H1<=3;H1++)for(let H2=1;H2<=3;H2++){
 const mA=Math.min(a,H1),mH=Math.min(h,H2);
 const cells=[
  [['B',1],['T',1]], [['C',1],['T',1]], [['H',1],['P',1]],
  [['H',H1],['T',a]],[['H',H2],['T',h]],[['S',1]]
 ];
 const chars=['B','C','H','P','S','T'];
 const score=(u)=>cells.map(z=>Math.min(...[-1,0].map(b=>z.reduce((s,[g,n])=>s+(u[g]+b!==0?n:0),0)))).reduce((a,b)=>a+b,0);
 let cost=Infinity;
 for(let k=0;k<1<<chars.length;k++){
  const u=Object.fromEntries(chars.map((g,i)=>[g,(k>>i)&1]));
  if(u.H!==u.T)cost=Math.min(cost,score(u));
 }
 const cycleOneGroupChangeCost=Math.min(a,h,H1,H2);
 if(cost!==mA+mH||cycleOneGroupChangeCost!==Math.min(mA,mH))throw Error('artificial additivity cell');
 cellsChecked++;
}
const out={
 C1100:{TCountKnown:6,THTPairs:tPairs,uniqueIndependentMixedCellCycle:'same H/T contrast in two HT cells',exactFaceReplicationNewAssumption:true,arbitraryUnknownFaceReplacements:true},
 C1101:{distanceBetweenAdditiveAndNonadditiveModels:'min(mA,mH)',distanceBetweenDifferentHTContrastsWithinAdditiveModel:'mA+mH',mMeansSmallerScoredClassGroupInEachHTCell:true,artificialGroupCountChecks:cellsChecked},
 C1102:{possiblePairedDistancesTestThenEstimation:pairs,actualHTSmallestGroupsAvailable:false},
 C1103:{necessaryAndSufficientSeparationForUniformCorrectionOfOneUnknownFaceFault:3,testCanUniformlySeparateModels:false,contrastCanUniformlyRecoverForSomeButNotAllAllocations:true,conditionAtLeastOneHTCellHasTwoScoredFacesOfEachClass:true},
 C1104:{oneKnownFaceErasureDifferentQuestion:true,c926KnownFaceLossBoundCompatible:true,allOtherClassContrastsRecoverableNotAsserted:true},
 C1105:{minimalAdditionalInputs:'two anonymized H/T face counts per cell after the fixed exposure gate, only under the exact-noiseless-replication assumption',noEmpiricalFaceNoiseMeasured:true},
 C1106:{manuscriptMeansOrWordsIndependentlyVerified:0,sourceDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

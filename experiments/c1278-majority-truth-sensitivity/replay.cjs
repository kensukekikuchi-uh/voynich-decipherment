'use strict';
const x={full:{N:953,hDoubleLo:452,compDoubleHi:393,hMajorityCalls:1405,gMajorityCalls:1153,fold:[34,25]},supported:{fold:[12,-11],pooled:1}};
const D=x.full.hDoubleLo-x.full.compDoubleHi;
function budget(n){return n>0?{margin:n,maximumReversalsOnly:Math.floor((n-1)/2),maximumExcludedOnly:n-1}:{margin:n,guaranteedPositiveBeforeChanges:false};}
const S=[1,0,-1], ap=[1,0,0];
const values=S.map((s,i)=>S.map((t,j)=>[s-t,ap[i]-ap[j]]));
function maxDrop(cells,r,u) {
 const obs=[];for(let i=0;i<3;i++)for(let j=0;j<3;j++)for(let c=0;c<cells[i][j];c++)obs.push(values[i][j]);
 let D=Array.from({length:r+1},()=>Array(u+1).fill(0));
 for(const [a,b] of obs){
  const next=D.map(x=>[...x]);
  for(let i=0;i<=r;i++)for(let j=0;j<=u;j++){
   if(i<r)next[i+1][j]=Math.max(next[i+1][j],D[i][j]+a);
   if(j<u)next[i][j+1]=Math.max(next[i][j+1],D[i][j]+b);
  }D=next;
 }
 return Math.max(...D.flat());
}
const numericalToy=[[0,1,0],[0,0,1],[0,0,0]];
if(maxDrop(numericalToy,1,1)!==2)throw Error('joint budgets test');
function closed(A,B,C,r,u){
 const a=Math.min(r,A),c=Math.min(r-a,C),b=Math.min(r-a-c,B);
 return 2*a+c+b+Math.min(u,A-a+B-b);
}
let abstractAllocatorChecks=0;
for(let A=0;A<=3;A++)for(let B=0;B<=3;B++)for(let C=0;C<=3;C++)for(let r=0;r<=4;r++)for(let u=0;u<=4;u++){
 const counts=[[0,B,A],[0,0,C],[0,0,0]];
 if(closed(A,B,C,r,u)!==maxDrop(counts,r,u))throw Error('joint allocation formula');
 abstractAllocatorChecks++;
}
const allReverseDrop=x.full.hMajorityCalls-x.full.gMajorityCalls;
const dissent=[193,367,393], orders=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
const oldHLower=x.full.hDoubleLo;
const groupLower=(r,u)=>Math.min(...orders.map(([f,m,l])=>oldHLower-dissent[l]-2*r[f]-r[m]-u[f]-u[m]));
const concentrated=dissent.map((N,j)=>{
 let last=0;for(let r=0;r<=N;r++){const a=[0,0,0];a[j]=r;if(groupLower(a,[0,0,0])>0)last=r;}
 return last;
});
if(concentrated.join()!=='29,29,42'||groupLower([0,0,0],[0,0,84])!==1||groupLower([0,0,0],[0,0,85])!==0)throw Error('dissent group budgets');
const out={
 C1278:{archivedAnchorCount:x.full.N,twoCallsPerAnchor:true,fullEditorialAdvantage:{pooled:D,folds:x.full.fold},bothSupportedFilterEditorialAdvantages:x.supported},
 C1279:{worstCaseLowerBoundForm:'D - 2*reversals - exclusions',fullPooled:budget(D),fullFolds:x.full.fold.map(budget),supportedPooled:budget(x.supported.pooled),supportedFolds:x.supported.fold.map(budget)},
 C1280:{categoryOrder:['bothMajority','mixedOrNeitherDouble','bothMinority'],pairedCellwiseDropValuesReversalExclusion:values,positiveDropCountsSufficient:["H++_comparator--","H++_comparatorMixed","HMixed_comparator--"],closedFormMatchesAbstractDPChecks:abstractAllocatorChecks,oneHCategoryByDissentingEditorTableSufficesForAllSixOrders:true,notAnArchivedPhysicalTruthTable:true},
 C1281:{syntheticJointBudgetOneEachMaximumDrop:2,fullHDoubleCountDifference:x.full.hMajorityCalls-x.full.N,fullGDoubleCountDifference:x.full.gMajorityCalls-x.full.N,hypotheticalFullReversalDropHVsG:allReverseDrop,hypotheticalFullReversalHVsGDoubleSuccessMarginBounds:[-193,57],hypotheticalFullReversalDeficitVsBestOrderAtLeast:143},
 C1282:{dissentGroupsZ_I_R:dissent,conditionalGroupLowerBoundByOrder:"452 minus n_last minus 2*r_first minus r_middle minus u_first minus u_middle",reversalsAllInSingleDissentGroupMaximumGuaranteeZ_I_R:concentrated,RGroupExclusionsOnlyMaxGuarantee:84,supportedBothMarginsByPriorityLastZ_I_R:[216,99,1],supportedBothConditionalRGroupReversalsOnlyTolerance:49,differentCallLevelScoreVsG:{oldMargin:allReverseDrop,perAnchorReversalMaxDrop:4,toleratedReversalsOnly:Math.floor((allReverseDrop-1)/4)},notIndependentTrialCount:true},
 C1283:{futureSeparateAttachmentAndSpellingTruthNeeded:true,actualNumberOfReversedOrExcludedAnchorsUnknown:true,archivedPairedCategoryTableObserved:false},
 C1284:{independentManuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

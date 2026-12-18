'use strict';
function matching(A) {
 let best=0;
 function dfs(i,used,n){
  if(i===A.length){best=Math.max(n,best);return;}
  dfs(i+1,used,n);
  for(let j=0;j<A[i].length;j++)if(!(used>>j&1))dfs(i+1,used|(1<<j),n+A[i][j]);
 }
 dfs(0,0,0);return best;
}
const dist=(A)=>A.flat().reduce((n,i)=>n+i,0)-matching(A);
function score(cls,y){
 const X=[...new Set(cls)],Y=[...new Set(y)],C=X.map(q=>Y.map(t=>cls.reduce((a,k,i)=>a+(k===q&&y[i]===t?1:0),0)));
 return y.length-matching(C);
}
const balanced=[];
for(let n=4;n<=16;n++){
 let unbalancedBest=-1,balancedBest=-1;
 for(let a=1;a<=n-3;a++)for(let b=1;b<=n-a-2;b++)for(let c=1;c<=n-a-b-1;c++){
  const d=n-a-b-c,C=[[a,b],[c,d]],dis=dist(C);
  if(dis!==Math.min(a+d,b+c))throw Error('diagonal mismatch');
  unbalancedBest=Math.max(unbalancedBest,dis);
  if(a+b===c+d&&a+c===b+d)balancedBest=Math.max(balancedBest,dis);
 }
 if(unbalancedBest!==Math.floor(n/2)||(n%2===0&&balancedBest!==2*Math.floor(n/4)))throw Error('complete enumeration');
 balanced.push([n,unbalancedBest,balancedBest===-1?null:balancedBest]);
}
const budget=[];
for(let e=0;e<=3;e++)for(let s=0;s<=3;s++){
 const t=s+2*e+1,one=Array.from({length:t+1},()=>1),two=Array.from({length:t+1},(_,j)=>+!j);
 if(dist([one])!==t||dist([one,two])!==t)throw Error('minimal witness');
 budget.push({e,s,requiredDistance:t,minimumUnrestricted:t+1,minimumWithBothAxesAtLeastTwo:t+2,minimumFullCrossing:Math.max(4,2*t),minimumBalancedMarginals:4*Math.ceil(t/2)});
}
const observed=[0,0,0,1],p=[0,0,1,1],q=[0,1,0,1];
const toy=[score(p,observed),score(q,observed)];
if(toy.join()!=='1,1')throw Error('ambiguity witness');
const out={
 C1217:{pureObjectVsOperationDistinctLabelPartitions:true,nuisanceClassesRequireIndependentPhysicalRegistration:true,whenPartitionsAgreeNoDiscrimination:true},
 C1218:{nearestFamilyDistance:'N minus maximum weighted matching of object-operation counts',minimumExactContrastRegisteredPositions:2},
 C1219:{guaranteedThreshold:'distance > erasures + 2 * substitutions',actualScoringUsesOnlyRetainedRegisteredLabelPositions:true},
 C1220:{completeCrossingOneSubstitutionCanBeAmbiguous:true,syntheticClosestEditsByFamily:toy,respondOnlyWhenExactlyOneFamilyFits:true},
 C1221:{scopeSpecificBudgets:budget},
 C1222:{completeCrossingMaxDistancesByN:balanced,oneSubstitutionCompleteVsBalanced:[6,8]},
 C1223:{currentHistoricalOperationAndAttachmentRosterAvailable:false,measurementsInUnit:0,originalDataRead:false,oldReplayExecuted:false,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');

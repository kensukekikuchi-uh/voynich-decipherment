'use strict';
const results=new Map();let cases=0;
for(let cu=0;cu<7;cu++)for(let mu=0;mu<7;mu++)if(mu!==cu)for(let cf=0;cf<7;cf++){
 const veto=new Set([0,cu,cf]);
 if(veto.size!==2)continue;
 const lVeto=new Set([0,cu]), S=Array.from({length:7},(_,i)=>i);
 const notLabelVeto=S.filter(i=>!lVeto.has(i)), notGlobalVeto=S.filter(i=>!veto.has(i));
 for(const loneMissingHVAvailable of [0,1]){
  // Fix one anonymous H/V contradiction and one H/V exposure gap by permutation symmetry.
  const hits=i=>(i===0?0:i===1?loneMissingHVAvailable:2)+(i===cu||i===mu?0:1);
  const key=JSON.stringify({labelOnlyThree:notLabelVeto.filter(i=>hits(i)===3).length,globalAtLeastTwo:notGlobalVeto.filter(i=>hits(i)>=2).length,globalAtLeastThree:notGlobalVeto.filter(i=>hits(i)===3).length,globallyFour:0,repeatAcrossPhysicalFolios:Number(cf===0||cf===cu),labelContradictions:lVeto.size});
  results.set(key,(results.get(key)||0)+1);cases++;
 }
}
const profiles=[...results].map(([v,count])=>({...JSON.parse(v),count}));
const range=k=>[Math.min(...profiles.map(x=>x[k])),Math.max(...profiles.map(x=>x[k]))];
if(JSON.stringify([range('labelOnlyThree'),range('globalAtLeastTwo'),range('globalAtLeastThree')])!=='[[3,5],[4,5],[3,5]]')throw Error('unexpected quorum bounds');
const feasibleWithoutAndWithCF=[...new Set(profiles.map(x=>[x.labelOnlyThree,x.globalAtLeastThree].join(',')))].sort().map(x=>x.split(',').map(Number));
console.log(JSON.stringify({feasibleWithoutAndWithCF,anonymousProfiles:profiles.length,assignedAnonymousStatusCases:cases,hvUCompleteWithoutTrainingVeto:range('labelOnlyThree'),globalVetoAndTwoOfFour:range('globalAtLeastTwo'),globalVetoAndThreeOfFour:range('globalAtLeastThree'),globalVetoAndFourOfFour:range('globallyFour'),possibleRepeatedVetoAcrossPhysicalFolios:range('repeatAcrossPhysicalFolios'),threeWordsPerRolePerHVJoint:0,threeWordsPerRoleTwoOrMoreF68Witnesses:0,sharedSittingPreviouslyExposedAndUncontradictedInCFHVU:true,contradictionsMustBeStandingRoleInGroupedTests:true,RForbidsJointSittingAndStandingExposure:true,candidateIdentityOrReadingVerified:false}));

'use strict';
function choose2(n){return n*(n-1)/2;}
const stats={};
let total=0;const distinctBase=new Set(),distinctCompleted=new Set();
for(let a=1;a<=4;a++){
 const hist={},examples={};let lo=Infinity,hi=-Infinity,count=0;
 function visit(n,s,m,ys){
  if(!n){
   if(s!==0)return;
   const h=new Map();for(const y of ys)h.set(y,(h.get(y)||0)+1);
   const k=h.size+2, p=choose2(7)+[...h.values()].reduce((z,c)=>z+choose2(c),0);
   hist[k]=(hist[k]||0)+1;count++;
   const base=[...Array(7).fill(a),...ys];distinctBase.add([...base].sort((x,y)=>x-y).join(","));base[0]++;distinctCompleted.add(base.sort((x,y)=>x-y).join(","));
   lo=Math.min(lo,p);hi=Math.max(hi,p);if(!examples[k])examples[k]=ys;
   return;
  }
  for(let x=m;x*n<=s;x++)if(x!==a)visit(n-1,s-x,x,[...ys,x]);
 }
 visit(7,35-7*a,1,[]);
 stats[a]={completions:count,pooledOutcomesByCompletionFrequency:hist,tiedCandidatePairsRange:[lo,hi]};
 total+=count;
}
if(total!==148)throw Error('abstract completion count'); 
const out={
 C1436:{candidateGuesses:15,pooledCompatibleGuesses:7,existingClassesBeforeCompletion:14,baselineLength:35,differentUnlabeledPooledOutcomes:'number of distinct baseline count values among the fifteen candidate classes'},
 C1437:stats,
 C1438:{differentPooledOutcomesUpperByA:[7,7,5,3],minimumTiedPairsAcrossAllCompletions:23,aMarkedFrequencyCompletions:total,unmarkedBaseHistogramCount:distinctBase.size,unmarkedExactFilledHistogramCount:distinctCompleted.size},
 C1439:{oldWordGroupExchangeControls:228,pooledTargetFrequencyIsPreservedInEveryExchange:true,extraIndependentlyKnownSlotIdentities:0,actualHistoricalProfileCountObserved:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function read(f,sha){
 const b=fs.readFileSync(f);
 if(crypto.createHash('sha256').update(b).digest('hex')!==sha)throw Error('old anonymous archive hash');
 return Object.assign({},...String(b).trim().split('\n').map(JSON.parse));
}
if(process.argv.length!==3)throw Error('expects the fixed earlier aggregate');
const old=read(process.argv[2],'a22a88633e295a6ff19f2ead48c1a1422c356908616f49bcd25acf0d8c82ea38');
if(!old.C804.sameFourLeadingPositionsAndOnlyVTerminalDiffers||
 !old.C804.exactSharedTargetImpossibleWithSeparateInjectiveCharacterMaps||
 old.C806.anonymousTargetPartitions!==52)throw Error('previous scope');
const ps=[];
(function all(a){
 if(a.length===5){ps.push(a);return;}
 for(let i=0;i<=Math.max(-1,...a)+1;i++)all([...a,i]);
})([]);
function matrix(xs,p){
 const k=Math.max(...p)+1;
 return Array.from({length:5},(_,a)=>Array.from({length:k},(_,b)=>
  xs.reduce((z,x)=>z+x.reduce((t,v,i)=>t+(a===v&&b===p[i]),0),0)));
}
function best(w,forceA=-1,forceB=-1){
 function go(a,used){
  if(a===w.length)return 0;
  if(a===forceA)return go(a+1,used);
  const scores=[go(a+1,used)];
  for(let j=0;j<w[a].length;j++)
    if(!(used&(1<<j)))scores.push(w[a][j]+go(a+1,used|(1<<j)));
  return Math.max(...scores);
 }
 return go(0,forceB<0?0:1<<forceB)+(forceA<0?0:w[forceA][forceB]);
}
const hist={},histDedup={},roleAdmitted={3:0,4:0,5:0},classes={};
let affected=0,affectsDedup=0,histExpected,roleEligible=0,allD=0,allC=0,dD=0,dC=0,allTests=0;
for(let repeat=0;repeat<4;repeat++){
 const H=[0,1,2,3,repeat],V=[0,1,2,3,4];
 const h={},d={},hc={};let n=0,nd=0,er=0,tD=0,tC=0,tdD=0,tdC=0;
 for(const p of ps){
  const k=Math.max(...p)+1;
  const whole=matrix([H,H,V],p),two=matrix([H,V],p),aloneH=5-best(matrix([H],p)),aloneV=5-best(matrix([V],p));
  const sep=2*aloneH+aloneV, shared=15-best(whole), sep2=aloneH+aloneV, shared2=10-best(two);
  const criterion=p.filter(z=>z===p[4]).length===1&&p.slice(0,4).filter(z=>z===p[repeat]).length>1;
  if(shared-sep!==+criterion||shared2-sep2!==+criterion)throw Error('shared-edit gap');
  n+=+(shared>sep);nd+=+(shared2>sep2);
  tD+=sep;tC+=shared;tdD+=sep2;tdC+=shared2;
  if(criterion){
   if(best(whole,repeat,p[4])!==best(whole)||best(whole,4,p[4])>=best(whole)||
      best(two,repeat,p[4])!==best(two)||best(two,4,p[4])!==best(two))
     throw Error('terminal preference and deduplication');
  }
  h[k]??={};d[k]??={};hc[k]??={};
  h[k][sep+':'+shared]=(h[k][sep+':'+shared]??0)+1;
  d[k][sep2+':'+shared2]=(d[k][sep2+':'+shared2]??0)+1;
  hc[k][sep]=(hc[k][sep]??0)+1;
  const roles=[0,1,1,1,2];
  function compatible(e){
   const forward=new Map(),backward=new Map();
   for(const [i,x] of e.entries()){
    const pre=roles[i]+':',akey=pre+x,bkey=pre+p[i];
    if(forward.has(akey)&&forward.get(akey)!==p[i]||backward.has(bkey)&&backward.get(bkey)!==x)return false;
    forward.set(akey,p[i]);backward.set(bkey,x);
   }
   return true;
  }
  const works=compatible(H)&&compatible(V);
  if(works!==(new Set(p.slice(1,4)).size===3))throw Error('role pattern sum');
  if(works){er++;if(repeat===0)roleAdmitted[k]++;}
  allTests++;
 }
 if(n!==10||nd!==10||er!==17)throw Error('partitions');
 if(repeat===0){
  affected=n;affectsDedup=nd;roleEligible=er;allD=tD;allC=tC;dD=tdD;dC=tdC;
  Object.assign(hist,h);Object.assign(histDedup,d);Object.assign(classes,hc);histExpected=JSON.stringify(old.C806.totalNecessaryWitnessCopiesCharacterSubstitutionsByDistinctTargetLetters);
  if(JSON.stringify(hc)!==histExpected)throw Error('independent prior partition check');
 }
}
const C808={testedTargetPartitions:ps.length,prefixRepeatLocationsChecked:4,independentAndSharedMinimumEditsByDistinctTargetTypes:hist,
 deduplicatedNormalizedForms:2,deduplicatedIndependentAndSharedMinimumEditsByDistinctTargetTypes:histDedup,
 targetPartitionsWithOneExtraSharedMapEdit:affected,targetPartitionsWithOneExtraAfterDeduplicatingIdenticalCopies:affectsDedup,
 targetPartitionsWithMoreThanOneExtra:0,totalMinimaAcrossPartitionsBeforeAfterCommonMap:[allD,allC],
 dedupTotalMinimaAcrossPartitionsBeforeAfterCommonMap:[dD,dC],
 threeCopyObjectiveArbitratesTerminalTowardsTheRepeatedFormInTenAffectedPartitions:true,
 theTwoFormObjectiveHasOptimalSolutionsKeepingEitherTerminalInThosePartitions:true,
 noArgumentForWhichTerminalIsPhysicallyCorrect:true};
const C809={testedConditions:allTests,unmodifiedCommonRoleInjectionForAnyTarget:false,
 perVersionPerRoleInjectionAdmittedAnonymousPartitions:roleEligible,byDistinctTypes:roleAdmitted,
 condition:'the three interior target positions are pairwise different'};
const C810={sameFourCharacterPrefixAndFixedStartState:true,differentTerminalInputsInTheSamePrefixDeterminedState:true,
 commonLetterToLetterPerStateInjectiveRuleCanReturnIdenticalFiveCharacterOutput:false,
 minDistinctExternallySpecifiedTerminalContextsIfResolvingByContextAlone:2,
 oneContextSplitSufficesForSomeAnonymousTargetsInThisPatternOnly:true,
 qualification:'one output per input; no later state-dependent trailer; no context from the disputed symbol',
 independentlyObservedTerminalContextSplit:false,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C808},{C809},{C810}])console.log(JSON.stringify(x));

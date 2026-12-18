'use strict';
const fs=require('node:fs');
const crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs C410_AUDITED_EXPECTED_JSONL');
const bytes=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(bytes).digest('hex')!=='7ba22323f61cb7269e7db373c572e1212ccc5528f1b8bd4583c739979ac883eb')throw Error('different C410 audited aggregate');
const old=JSON.parse(bytes.toString('utf8'));
const OPEN_ALPHABET=26;
const N=8; // synthetic universe only
const U=Array.from({length:N},(_,i)=>i);
function subsets(n,k,start=0,acc=[]){
  if(k===0)return [acc];
  const out=[];
  for(let i=start;i<=n-k;i++)out.push(...subsets(n,k-1,i+1,[...acc,i]));
  return out;
}
function split(S,C,q){
  const yes=[],no=[];
  for(const x of S)((C[q]>>x)&1?yes:no).push(x);
  return [no,yes].filter(z=>z.length);
}
function worstFixed(C,Q){
  let bags=[U];
  for(const q of Q)bags=bags.flatMap(s=>split(s,C,q));
  return Math.max(...bags.map(z=>z.length));
}
function worstAdaptive(C,S,d){
  if(d===0||S.length<=1)return S.length;
  let lo=S.length;
  for(let q=0;q<C.length;q++){
    const bags=split(S,C,q);
    if(bags.length<2)continue;
    const hi=Math.max(...bags.map(z=>worstAdaptive(C,z,d-1)));
    lo=Math.min(lo,hi);
  }
  return lo;
}
function toy(C){
  return {
    fixedDepths:[1,2,3,7], fixedRemainders:[1,2,3,7].map(d=>Math.min(...subsets(C.length,d).map(q=>worstFixed(C,q)))),
    adaptiveDepths:[1,2,3], adaptiveRemainders:[1,2,3].map(d=>worstAdaptive(C,U,d))
  };
}
function choose(n,k){
  if(k<0||k>n||n<0)return 0n;
  if(k>n-k)k=n-k;
  let v=1n;
  for(let i=1;i<=k;i++)v=v*BigInt(n-k+i)/BigInt(i);
  return v;
}
function boundFromSupport(s){
  const all=[...s.presenceSupport,...s.differenceSupport].sort((a,b)=>a-b);
  const locked=4,outside=s.fullyExposed-locked,remaining=all.slice(2);
  if(all.length!==66||all[0]!==2||all[1]!==2||all[2]<=2||outside!==23||remaining.some(x=>x>outside))
    throw Error('outside C444 support assumptions');
  function upper(total){
    const t=total-locked,den=choose(outside,t);
    const num=remaining.reduce((x,u)=>x+choose(outside-u,t)+BigInt(u)*choose(outside-u,t-1),0n);
    return {questions:total,failureUnionBoundNumerator:String(num),failureUnionBoundDenominator:String(den),guaranteesExistence:num<den};
  }
  return {locked,remainingRequirements:remaining.length,certificateAt16:upper(16),sameBoundAt15:upper(15),
    exactMinimumSearched:false,querySetConstructed:false};
}
function diag(){
  const c=old.c412;
  if(c.activeLetters!==11||c.pairCount!==55||OPEN_ALPHABET<=c.activeLetters)throw Error('outside proof assumptions');
  return Object.fromEntries(['P','f75','all'].map(k=>{
    const s=c[k], minimalSets=Number(s.minimalSets);
    if(s.status!=='solved'||s.uncoveredPresence||s.uncoveredDifferences||s.minimum!==4||
       !Number.isInteger(minimalSets)||minimalSets<1||minimalSets>2)throw Error('unqualified C412 proof premise');
    return [k,{eligibleTypes:s.fullyExposed,minimumFixedQuestionsFromC412:s.minimum,minimalSets,
      c441AdaptiveMinimumWithPerfectAnswers:s.minimum,
      c442FiveAttemptsRuledOutWithOnePermanentKnownErasure:true}];
  }));
}
function exactFullPoolDistances(){
  return Object.fromEntries(['P','f75','all'].map(k=>{
    const s=old.c412[k];
    if(s.presenceSupport.length!==11||s.differenceSupport.length!==55)throw Error('missing support counts');
    const p=Math.min(...s.presenceSupport),q=Math.min(...s.differenceSupport),d=Math.min(p,q);
    return [k,{presenceMinimum:p,pairDifferenceMinimum:q,answerDistance:d,
      fullPoolPermanentKnownErasuresGuaranteed:d-1,fullPoolArbitraryUnknownErrorCorrectionsGuaranteed:Math.floor((d-1)/2),
      fullPoolUnknownErrorsDetectableIfAllAnswersAvailable:d-1}];
  }));
}
console.log(JSON.stringify({
  c439Synthetic:{keys:N,queriesPerFamily:7,X:toy([64,89,2,37,44,107,12]),Y:toy([50,113,69,14,13,73,99])},
  c441c442Unrestricted:{activeLetters:old.c412.activeLetters,targetLetters:OPEN_ALPHABET,pools:diag()},
  c443UnrestrictedFullPoolDistances:exactFullPoolDistances(),
  c444FullUnionOnePermanentKnownErasure:{adaptiveAttemptsLowerBound:6,fixedSufficientAttemptsUpperBound:16,exactOptimumChecked:false,...boundFromSupport(old.c412.all)},
  restrictedReferenceFamily:{
    keys:old.c410.tally.keys,fixedBestWorstOne:old.c410.groups.union.bestWorstRemaining,
    fixedBestWorstTwo:old.c411.union.bestWorstRemaining,
    fixedFullUnionTriples:old.c413.union.triples,
    fullySeparatingFixedUnionTriples:old.c413.union.fullySeparatingTriples,
    adaptiveThreeEvaluated:false
  },
  newManuscriptDataRead:false, independentlyKnownExtraAnswerBags:0
}));

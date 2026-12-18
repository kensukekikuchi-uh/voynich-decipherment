'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: pass C415 expected and method');
const a=fs.readFileSync(process.argv[2]),b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='8574330dd40e0c472e9b05e3465ee04a9dd01fb317d2e4682d41ce1bde94a156'||sha(b)!=='83a90e0c953fa3deb24ccf5e1bdb766f60cfac20c160eb854d6ebec179d44a35')throw Error('wrong predecessor');
const {c415}=JSON.parse(a.toString('utf8'));
const C529={},C530={},C531={},C533={};
const sum=x=>x.reduce((s,t)=>s+t,0), fields=['bestWords','bestWindows'], keys=['agreedWords','agreedWindows'];
for(const [name,x] of Object.entries(c415.arms)){
 if(c415.active!==11||x.inactive!==5||x.status!=='complete'||x.budget.length!==6)throw Error('fixed observed alphabet');
 const [B0,B1,B2,B3,B4,B5]=x.budget;
 if(B0.bestWindows||B1.windowMaximizers!==1||B1.wordMaximizers!==1||
    B4.wordMaximizers!==1||B4.windowMaximizers!==1||B4.maximizersOfBoth!==1||
    B2.wordMaximizers!==1||B2.windowMaximizers!==1)throw Error('unique maxima or nesting base');
 const baselineBound=B1.bestWindows+(x.inactive-1)*(B1.bestWindows-1);
 C529[name]={totalAgreedFourWordWindows:x.agreedWindows,upperOneAdditionalEvenIfChosenSeparately:baselineBound,
  lowerRequiringTwoAdditional:x.agreedWindows-baselineBound};
 const lack=fields.map(k=>B5[k]-B4[k]);
 if(String(lack)!=='3,2'||B5.bestWords!==x.agreedWords||B5.bestWindows!==x.agreedWindows)throw Error('rare omission counts');
 C530[name]={sameRareOmissionBestForBothMeasures:true,rareWordPositions:lack[0],rareWindows:lack[1],
    otherSymbolsStrictlyLargerCounts:true,maximumWindowsRequiringAllFive:lack[1]};
 const steps=fields.map(k=>x.budget.slice(1,5).map((r,i)=>r[k]-x.budget[i][k]));
 if(steps.some((z,j)=>z.some(n=>n<=lack[j])))throw Error('rare omission not forced for smaller budgets');
 C531[name]={wordAndWindowMarginalGainsThroughBudgetFour:steps,forcedRareOmissionAtBudgets:[1,2,3,4]};
 C533[name]=Object.fromEntries(fields.map((field,j)=>{
   const base=B0[field],leader=B1[field]-base,PairLimit=B2[field]-B1[field],
     o=Math.min(leader-1,PairLimit),others=Array.from({length:3},(_,i)=>o-(o===PairLimit&&i>0?1:0));
   const up=base+leader+lack[j]+sum(others);
   return [j?'windows':'wordPositions',{full:x[keys[j]],base,leaderContribution:leader,rareContributionUpper:lack[j],
      remainingSingletonUpperVector:others,atMostOneAdditionalUpper:up,atLeastTwoAdditionalLower:x[keys[j]]-up}];
 }));
}
const P=c415.arms.strict.budget, Q=c415.arms.bang.budget;
if(Q[1].bestWords-P[1].bestWords!==Q[0].bestWords-P[0].bestWords||
   P.some((v,i)=>[0,1,3,4,5].includes(i)&&v.maximizersOfBoth!==1)||
   Q.some((v,i)=>[0,1,3,4,5].includes(i)&&v.maximizersOfBoth!==1)||
   P[2].maximizersOfBoth||Q[2].maximizersOfBoth)throw Error('nested common-optimum gate');
const lean=[P,Q].map(v=>v[1].bestWords-v[0].bestWords);
if([P,Q].some((v,i)=>v[4].bestWords-v[3].bestWords>=lean[i]))throw Error('best budget-1 symbol not forced in budget3');
const C532={bothNotationArmsHaveSameBudgetOneWinner:true,crossNotationSameRareExcludedSymbol:true,
 uniqueCommonOptimalBudgetChain:[0,1,3,4,5],noCommonBudgetTwoOptimum:true,
 crossNotationBudgetThreeEqualityNotImplied:true};
const C534={additionalAgreedWordPositions:c415.arms.bang.agreedWords-c415.arms.strict.agreedWords,
 additionalAgreedWindows:c415.arms.bang.agreedWindows-c415.arms.strict.agreedWindows,
 newAlreadyActiveWordPositions:Q[0].bestWords-P[0].bestWords,
 newWordPositionsWithOnlyTheCommonLeaderMissing:(Q[1].bestWords-Q[0].bestWords)-(P[1].bestWords-P[0].bestWords),
 newWindowsWithOnlyTheCommonLeaderMissing:(Q[1].bestWindows-Q[0].bestWindows)-(P[1].bestWindows-P[0].bestWindows),
 newOneSymbolWindowsMustContainANewAlreadyActiveWordPosition:true};
if(C534.newWordPositionsWithOnlyTheCommonLeaderMissing!==0||Q[0].bestWindows||P[0].bestWindows)throw Error('different incremental coverage');
console.log(JSON.stringify({C529,C530,C531,C532,C533,C534,originalDataRead:false,actualSymbolIdentitiesRecovered:false,
 independentlyVerifiedManuscriptReadings:0}));

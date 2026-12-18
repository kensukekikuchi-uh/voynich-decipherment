'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function checked(p,h){
 const s=fs.readFileSync(p);
 if(crypto.createHash('sha256').update(s).digest('hex')!==h)throw Error('anonymous predecessor SHA');
 return Object.assign({},...String(s).trim().split('\n').map(JSON.parse));
}
if(process.argv.length!==4)throw Error('both anonymous predecessors required');
const q=checked(process.argv[2],'38798f85794b768f8da51dd352e1294406e843fceb370e0eecca1cd995dc0be8');
const old=checked(process.argv[3],'d9daebc740da15747463e8e35f2b3140ad25a67b21f1e01244adbe96dbbc40ce');
const n=q.C839['H>V'].exposed,h=36,v=28,le=old.C702.find(x=>x.method==='L'),ee=old.C702.find(x=>x.method==='E');
if(n!==44||String(le.sameNumericRowReciprocalBothOriginalSingletonBound)!=='20,28'||
 ee.sameNumericRowReciprocalBothOriginalSingletonBound[1]!==18)throw Error('fixed comparison gates');
const ks=n=>Array.from({length:n},(_,i)=>i);
const meet=(A,B)=>[...A].filter(i=>B.has(i)).length;
let checks=0;
for(let t=20;t<=28;t++)for(const a of [0,1])for(const b of [0,1]){
 const H=new Set(ks(h)),V=new Set([...ks(t),...ks(v-t).map(x=>x+h)]);
 const hu=a?ks(n).filter(x=>!H.has(x)):[null],vu=b?ks(n).filter(x=>!V.has(x)):[null];
 const scores=[];
 for(const x of hu)for(const y of vu){
  scores.push(meet(new Set([...H,...(x===null?[]:[x])]),new Set([...V,...(y===null?[]:[y])]))-t);checks++;
 }
 if(Math.min(...scores)!==Math.max(0,20+a+b-t)||Math.max(...scores)!==Math.min(a+b,28+b-t))
  throw Error('abstract old true-singleton overlap');
}
const byBranch={};
for(const [hType,a] of Object.entries(q.C840['H>V']))for(const [vType,b] of Object.entries(q.C840['V>H'])){
 const ah=a.uniqueTrue-h,av=b.uniqueTrue-v;
 byBranch[hType+':'+vType]={sameNumberReciprocalSingletons:[20+ah+av,28+av],
  additionalSameNumberReciprocalSingletonsBeyondLiteralAtMost:ah+av,
  extraSameNumberReciprocalSingletonsAboveAlwaysEAtLeast:2+ah+av,
  offNumberReciprocalSingletonsAtMost:Math.min(a.wrongOnlyQueryCount,b.wrongOnlyQueryCount)};
}
const C842={sameExposedQueriesAndSameEditorialNumberUniverse:n,
 sufficientFutureAnonymousFields:['which of three classes the one added correct row came from','sum of E wrong-row incidences over L-empty queries'],
 futureFlagsObserved:false,notInformationTheoreticMinimality:true,noRequestToRecoverOriginalFiles:true};
const C843={oldReciprocityUsesSingletonsInOriginalDirectedLists:true,
 stagePreservesEveryReciprocalSingletonPairFromEachBaselineEvenWhenWrong:true,
 oldLiteralTrueBothOriginalSingletonRange:[20,28],oldAlwaysEUpper:18,
 stageBranches:byBranch,abstractSingletonSetFixturesChecked:checks,
 globalStageSameNumberFractionUnderReferenceMetricLower:[20,23],
 exactActualAddedTrueAndFalseReciprocalsUnknown:true,
 noPhysicalPositionOrSemanticAdjudication:true,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C842},{C843}])console.log(JSON.stringify(x));

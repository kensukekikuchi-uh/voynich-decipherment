'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3d83936ce69d51a07631f42ff3bc1bff618a9531be9548fb46362edad7975c42","985098399fb843bb80f715155b24426e0ca9babe97af997d52e93dc8e63a1668","1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==6)throw Error('pass C266 and C268 old aggregate and method pairs');
const src=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong archive');return b.toString('utf8')});
const pre=src[0].trim().split('\n').map(JSON.parse), post=JSON.parse(src[2]);
const A=Array.from({length:79},(_,i)=>({q:0,ex:i<4,j:i<4?i:i-4}));
const B=Array.from({length:50},(_,i)=>({q:1,ex:i<4,j:i<4?i:i-4}));
const rows=[...A,...B];
function give({q,ex,j},ed){
 if(ex){
  if(q===0)return j===0||j===1?1:0;
  return j<2?1:j===2?2:0;
 }
 if(q===0){
  if((ed===0&&j>=55)||(ed===2&&j===54))return -1;
  if(j>=1&&j<=4)return 1;
  if(ed===1&&j>=55&&j<=58)return 1;
  if(ed===2&&j>=55&&j<=57)return 1;
  return 0;
 }
 if(j===45)return -2;
 if((ed===0&&j>=36)||(ed===2&&j===44))return -1;
 if(ed===0&&j===1)return 2;
 if((ed===1||ed===2)&&j===2)return ed===1?1:2;
 if((ed===1||ed===2)&&j===36)return 1;
 return 0;
}
const all=rows.map(r=>({...r,v:[0,1,2].map(i=>give(r,i))}));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const tab=(R,i)=>[R.length,...[-2,-1,0,1,2].map(d=>R.filter(x=>x.v[i]===d).length)];
const archivedChecks=[];
for(const [ed,[edition,t]] of pre.entries()){
 const z=post.versions[ed], old=[tab(all,ed),tab(all.filter(r=>r.q===0),ed),tab(all.filter(r=>r.q===1),ed)];
 if(!same(old,t))throw Error('fixture fails original scope');
 const [n,m,imp,...hist]=tab(all.filter(r=>!r.ex),ed);
 if(!same([n,m,imp,hist],[z.total,z.missing,z.impure,z.hist]))throw Error('fixture fails outside-example scope');
 archivedChecks.push({edition,fullByAllOddEven:old,outsideExcluded:[n,m,imp,...hist]});
}
const outsideCommon=all.filter(q=>!q.ex&&q.v.every(y=>y>=0));
const byJoint=(R,k)=>R.filter(r=>r.v.filter(x=>x>0).length===k).length;
if(outsideCommon.length!==post.common||!same([0,1,2,3].map(k=>byJoint(outsideCommon,k)),post.hist)||
 outsideCommon.filter(r=>r.v.every(x=>x===1)).length!==post.single||post.single!==post.spell||post.single!==post.both)
 throw Error('fixture fails shared coverage boundaries');
const C647={anonymousFixtureMatchesWholeFoldAndOutsideReportedCounts:archivedChecks,
 commonOutsideEligibleCount:outsideCommon.length,
 commonOutsideNumberOfEditionsPositiveHistogram:[0,1,2,3].map(k=>byJoint(outsideCommon,k)),
 declaredJointPositiveEqualityLabelsCompatibleWithPriorAggregateOnly:outsideCommon.filter(r=>r.v.every(x=>x===1)).length,
 physicalFoliosOrActualUnmeasuredCovariatesNotIdentified:true};
function rates(m,inside,pred,i){
 const rows=m.filter(r=>r.ex===inside&&r.v[i]>=0&&pred(r));
 return [rows.filter(r=>r.v[i]>0).length,rows.length];
}
const stratumX=r=>r.v.every(x=>x>0)||(r.ex&&r.q===0&&r.j===2);
const C648={illustrativeUnobservedStratumWasDefinedUsingOutcome:true,doNotInferActualCurrierAssignment:true,
 byEdition:pre.map(([edition],i)=>({edition,
  syntheticStratumX:{excluded:rates(all,true,stratumX,i),retained:rates(all,false,stratumX,i)},
  complementaryStratum:{excluded:rates(all,true,r=>!stratumX(r),i),retained:rates(all,false,r=>!stratumX(r),i)}}))};
const leaf=post.posthocLeafDiagnostic;
if(leaf.remainingDistinctFolioNumbers!==2||leaf.excludedDueToOppositeSide!==1||post.both!==4)
 throw Error('different grouped route scope');
const C649={positiveOutsideSameSpellingSingleDivisionPositionsBeforeOppositeSideExclusion:post.both,
 positiveOutsidePositionsRemaining:post.both-leaf.excludedDueToOppositeSide,
 distinctNumericFolioGroupsRemaining:leaf.remainingDistinctFolioNumbers,
 existsDisjointSplitWithTwoTrainingFolioNumbersAndOneTestFolioNumber:false,
 semanticAdjudicationTrialsActuallyScored:0};
console.log(JSON.stringify({C647,C648,C649,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

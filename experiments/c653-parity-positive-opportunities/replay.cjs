'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3d83936ce69d51a07631f42ff3bc1bff618a9531be9548fb46362edad7975c42","985098399fb843bb80f715155b24426e0ca9babe97af997d52e93dc8e63a1668","1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==6)throw Error('pass prior C266 and C268 archived output/method pairs');
const old=process.argv.slice(2).map((x,i)=>{const b=fs.readFileSync(x);if(sha(b)!==pins[i])throw Error('earlier archived input drift');return b.toString('utf8')});
const pre=old[0].trim().split('\n').map(JSON.parse), post=JSON.parse(old[2]);
const a=Array.from({length:79},(_,i)=>({q:0,ex:i<4,j:i<4?i:i-4}));
const b=Array.from({length:50},(_,i)=>({q:1,ex:i<4,j:i<4?i:i-4}));
const rows=[...a,...b], same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function fixture(two){
 function give({q,ex,j},ed){
  if(ex){
   if(two)return q===0?1:j===2?2:0;
   if(q===0)return j<2?1:0;
   return j<2?1:j===2?2:0;
  }
  if(q===0){
   if((ed===0&&j>=55)||(ed===2&&j===54))return -1;
   if(j>=1&&j<=(two?2:4))return 1;
   if(ed===1&&j>=55&&j<=58)return 1;
   if(ed===2&&j>=55&&j<=57)return 1;
   return 0;
  }
  if(j===45)return -2;
  if((ed===0&&j>=36)||(ed===2&&j===44))return -1;
  if(two&&(j===2||j===3))return 1;
  if(ed===0&&j===1)return 2;
  if((ed===1||ed===2)&&j===(two?4:2))return ed===1?1:2;
  if((ed===1||ed===2)&&j===36)return 1;
  return 0;
 }
 const x=rows.map(r=>({...r,states:[0,1,2].map(ed=>give(r,ed))}));
 const tab=(R,i)=>[R.length,...[-2,-1,0,1,2].map(k=>R.filter(r=>r.states[i]===k).length)];
 for(const [i,[,p]] of pre.entries()){
  const rec=[tab(x,i),tab(x.filter(r=>r.q===0),i),tab(x.filter(r=>r.q===1),i)];
  if(!same(rec,p))throw Error('synthetic fixture failed full parity marginals');
  const [n,m,u,...g]=tab(x.filter(r=>!r.ex),i), v=post.versions[i];
  if(!same([n,m,u,g],[v.total,v.missing,v.impure,v.hist]))throw Error('synthetic fixture failed admitted marginals');
 }
 const pool=x.filter(r=>!r.ex&&r.states.every(s=>s>=0));
 const hits=[0,1,2,3].map(k=>pool.filter(r=>r.states.filter(s=>s>0).length===k).length);
 const pos=pool.filter(r=>r.states.every(s=>s===1));
 if(pool.length!==post.common||!same(hits,post.hist)||pos.length!==post.both)throw Error('wrong archived joint summary under fixture');
 return {odd:pos.filter(r=>r.q===0).length,even:pos.filter(r=>r.q===1).length,
  sharedEligibleTotalByQuireParity:[0,1].map(k=>pool.filter(r=>r.q===k).length)};
}
const N=post.both, evenAll=pre[0][1][2][4], oddEligible=pre[0][1][1].slice(3).reduce((a,b)=>a+b,0),
 qMin=2,qMax=7; // only two even singles exist; total excluded singles are four, and even has a multiple.
const first=fixture(true), second=fixture(false);
if(first.odd!==N-evenAll||second.odd!==N)throw Error('archives differ for endpoints');
if(post.versions[0].hist[1]!==N)throw Error('ZL single-division class no longer exhausted by three-way positives');
const C653={outsideAllThreePositiveSingleDivisionCount:N,everyOutsideZLSingleDivisionPositionIsOneOfThoseFour:true,withOddQInZLMetadataBounds:[N-evenAll,N],
 withEvenQInZLMetadataBounds:[0,evenAll],anonymousEndpointWithTwoOdd:first,anonymousEndpointWithFourOdd:second};
const C654={usingZLQuireParityForPositionsInActualSharedSubset:true,
 commonlyEligibleOddQPositionBounds:[oddEligible-qMax-1,oddEligible-qMin],
 commonlyEligibleEvenQPositionBounds:[post.common-(oddEligible-qMin),post.common-(oddEligible-qMax-1)],
 conditionalTradeoff:'if exactly two of the four positives are odd, at least four excluded odd positions are needed; the shared odd eligible total is then at most 55'};
const change=post.posthocLeafDiagnostic.excludedDueToOppositeSide;
const C655={fixedPositivePositionsRemainingAfterSingleOppositeFaceExclusion:N-change,
 oddPositivePositionsConservativeBounds:[N-evenAll-change,N-change],
 existenceOfEvenPositiveNotGuaranteed:true,actualPhysicalQuireOrReferentNotInferred:true};
console.log(JSON.stringify({C653,C654,C655,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

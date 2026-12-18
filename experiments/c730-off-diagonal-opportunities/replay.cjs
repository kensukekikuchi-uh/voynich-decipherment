'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14","16d0feb1d07ee683a81f1d8ebe5bf9abc3be160be058d5c7f5ba0da30a0340d2"];
if(process.argv.length!==4)throw Error('pass pinned aggregate and frozen method');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===0?JSON.parse(t):t;});
function run(A,M){
const levels=[2,3,4,10], q=A.c341, source=(k,v)=>q[k][v].denominators;
const byLen=[],window=[];
for(let j=0;j<levels.length;j++){
 const k=levels[j],h=source(k,'H>V'),v=source(k,'V>H'), D=h[0]*h[3]-h[1],E=v[0]*v[3]-v[1];
 if(h[0]!==h[1]||v[1]!==v[3]||h[1]!==v[1]||h[0]!==v[3]||h[3]!==v[0]||D!==E)throw Error('mutual exposure archive');
 byLen.push({length:k,bothDirectionsSameDistinctH_V_OffDiagonalRowPairOpportunities:D,originalQueryCounts:[h[0],v[0]],correspondingRowExposure:h[1],literalWrongRowLinksByDirection:[q[k]['H>V'].L.all[4],q[k]['V>H'].L.all[4]]});
 const Hnested=levels.slice(j).map(a=>source(a,'H>V')[0]);
 let lowerSame=Hnested.reduce((r,n,t)=>{
  const s=t+1===Hnested.length?0:Hnested[t+1];
  return r+(n-s)*(t+1===Hnested.length?12-k:levels[j+t]-k+1);
 },0);
 const outside=h[3]-h[1];
 let vNested=h[1],previous=1;
 for(let z=j+1;z<levels.length;z++){
  const cutoff=levels[z],ws=cutoff===10?12-k:cutoff-k+1;
  const rows=source(cutoff,'H>V')[3];
  vNested+=Math.max(0,rows-outside,source(cutoff,'H>V')[1])*(ws-previous);
  previous=ws;
 }
 lowerSame=Math.max(lowerSame,vNested);
 if(k===2){
  const W3=source(3,'H>V')[2],W4=source(4,'H>V')[2];
  const shareThree=Math.max(0,source(3,'H>V')[3]-outside);
  const outsideAtLeastThreeRuns=W3-W4-shareThree;
  // The only long eligible row lies inside the common set, so outside runs are at most nine.
  lowerSame=Math.max(lowerSame,W4-6*outsideAtLeastThreeRuns+h[1]+shareThree);
 }
 const maxSame=h[2]-(h[3]-h[1]);
 if(maxSame<lowerSame)throw Error('impossible reported windows');
 window.push({length:k,forwardBothNumberSameWindowOpportunityBounds:[lowerSame,maxSame],forwardOffDiagonalWindowOpportunityBounds:[h[0]*h[2]-maxSame,h[0]*h[2]-lowerSame],reverseOffDiagonalWindowOpportunityCount:v[0]*v[2]-v[2],referenceMeaning:'one window each equals one positioned candidate occurrence in the old parser, not physical correspondence'});
}
if(source(10,'H>V').join()!=='1,1,2,1'||source(10,'V>H').join()!=='1,1,2,1'||byLen.map(x=>x.bothDirectionsSameDistinctH_V_OffDiagonalRowPairOpportunities).join()!=='1936,1054,594,0')throw Error('wrong old table');
if(!M.includes("function distance(a,b){if(a.length!==b.length||a.some((w,i)=>w.length!==b[i].length))return null")||!M.includes('const n=4,out={};const rows={};'))throw Error('could not confirm E1 prerejection scope');
const disjointWrong=[];
for(const k of levels){
 const r=['L','E','S','M'].map(rule=>{
  const a=q[k]['H>V'][rule].all[4],b=q[k]['V>H'][rule].all[4];
  return {rule,incorrectNumberedCandidateEdgeAnyDirectionBounds:[Math.max(a,b),Math.min(byLen.find(x=>x.length===k).bothDirectionsSameDistinctH_V_OffDiagonalRowPairOpportunities,a+b)]};
 });
 disjointWrong.push({k,r});
}
return {C730:{opportunitiesByLength:byLen,tenWordZeroOffDiagonalByConstruction:true,tenWordLiteralSuccessWithinEligibleNumberIsSeparate:true,independentPhysicalPositionsNotEnumerated:true},
C731:{fourWordE1OffDiagonalRowPairOpportunitiesBeforeLengthAndModelCompatibilityFilters:594,afterLengthFilterNotCounted:true,queryVersusTargetDirectionNotIndependentTrials:true},
C732:{windowOpportunities:window,forwardBoundsNotClaimedSharp:true,doesNotTreatCandidateWindowsAsPhysicalTruth:true},
C733:{wrongNumberedEdgesInAtLeastOneDirection:disjointWrong,sharedOffDiagonalEdgeIdentityUnknown:true,notIndependentFalseAlarmRate:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));

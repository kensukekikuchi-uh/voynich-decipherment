'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3d83936ce69d51a07631f42ff3bc1bff618a9531be9548fb46362edad7975c42","985098399fb843bb80f715155b24426e0ca9babe97af997d52e93dc8e63a1668","1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc"];
if(process.argv.length!==6)throw Error('pass C266 and C268 older output/method pairs');
const old=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior archive drift');return b.toString('utf8')});
const raw=old[0].trim().split('\n').map(JSON.parse), hold=JSON.parse(old[2]);
const sum=a=>a.reduce((x,y)=>x+y,0), range=a=>[Math.min(...a),Math.max(...a)];
const C643=[], C645=[];
for(const [i,[ed,stats]] of raw.entries()){
 const [all,A,B]=stats, v=hold.versions[i],
  row=([n,missing,impure,z,s,m])=>({n:n-missing-impure,h:[z,s,m]}),
  full=row(all), ar=row(A), bi=row(B);
 if(full.n-v.eligible!==v.excluded||v.excluded!==8||full.n!==sum(full.h)||
  ar.n+bi.n!==full.n||ar.h.some((x,i)=>x+bi.h[i]!==full.h[i]))throw Error('different opening inventory or cohorts');
 const h=full.h.map((x,j)=>x-v.hist[j]);
 if(String(h)!=='3,4,1')throw Error('unexpected excluded examples');
 C643.push({edition:ed,excludedEligible:full.n-v.eligible,excludedShapeDivisionCounts:h,
  outsideEligible:v.eligible,outsideShapePositive:v.hist[1]+v.hist[2],
  excludedShapePositive:h[1]+h[2],notAPrespecifiedSemanticHoldout:true});
 let possibilities=[];
 for(let inA=0;inA<=8;inA++)for(let sA=0;sA<=4;sA++)for(let mA=0;mA<=1;mA++){
  const n=[inA,8-inA], poss=[[inA-sA-mA,sA,mA],[8-inA-(4-sA)-(1-mA),4-sA,1-mA]];
  if(poss.some((x,j)=>x.some((n,i)=>n<0||n>[ar,bi][j].h[i])))continue;
  const gaps=[ar,bi].flatMap(({n:N,h},j)=>{
   const m=n[j], s=poss[j][1]+poss[j][2], S=h[1]+h[2];
   if(m===0)return [];
   return [[s*N-m*S,m*(N-m),j]];
  }).sort((x,y)=>y[0]*x[1]-x[0]*y[1]);
  possibilities.push({excludedOddQuire:{count:inA,single:sA,multiple:mA},highGap:gaps[0],byHeldQuireParity:gaps});
 }
 if(!possibilities.length)throw Error('no allocation');
 const min=possibilities.reduce((x,y)=>x.highGap[0]*y.highGap[1]<=y.highGap[0]*x.highGap[1]?x:y);
 if(min.highGap[0]<=0)throw Error('at least one group can be no more enriched within this archived specification');
 const universallyPresentAndEnrichedParities=[0,1].flatMap(j=>{
  const g=possibilities.map(x=>x.byHeldQuireParity.find(v=>v[2]===j));
  if(g.some(x=>!x||x[0]<=0))return [];
  const v=g.reduce((x,y)=>x[0]*y[1]<=y[0]*x[1]?x:y);
  return [{quireParity:j===0?'odd':'even',lowerBoundExcludedMinusOutside:v.slice(0,2)}];
 });
 C645.push({edition:ed,possibleExcludedQuireParityCountAllocations:possibilities.length,
   lowerBoundOnGreatestWithinQuireParityExcludedMinusOutsidePositiveFraction:min.highGap.slice(0,2),
   universallyPresentAndEnrichedParities,attainingAnonymousAllocation:min});
}
const p=[], jointly=new Map();
for(let a=0;a<=8;a++)for(let b=0;b<=8-a;b++)for(let c=0;c<=8-a-b;c++)
 for(let d=0;d<=8-a-b-c;d++)for(let e=0;e<=8-a-b-c-d;e++)for(let f=0;f<=8-a-b-c-d-e;f++)for(let g=0;g<=8-a-b-c-d-e-f;g++){
  const q=[a,b,c,d,e,f,g,8-a-b-c-d-e-f-g];
  if([1,2,4].every(k=>sum(q.map((x,i)=>i&k?x:0))===5)){
   p.push({zero:q[0],one:q[1]+q[2]+q[4],two:q[3]+q[5]+q[6],three:q[7]});
   const rows=q.flatMap((k,m)=>Array(k).fill(m)), full=rows.flatMap((m,i)=>m===7?[i]:[]);
   for(const a of rows.flatMap((m,i)=>m&1?[i]:[]))for(const b of rows.flatMap((m,i)=>m&2?[i]:[]))
   for(const c of rows.flatMap((m,i)=>m&4?[i]:[])){
    const s=full.filter(i=>i!==a&&i!==b&&i!==c).length;
    if(!jointly.has(full.length))jointly.set(full.length,new Set());
    jointly.get(full.length).add(s);
   }
  }
 }
const h=hold.hist, C644={allEightExcludedEligibleInAllThree:true,
 excludedPositionsWithPositiveInAllThreeBounds:range(p.map(x=>x.three)),
 excludedPositionsWithPositiveInAtLeastTwoBounds:range(p.map(x=>x.two+x.three)),
 excludedPositionsWithSingleDivisionInAllThreeBounds:range([...jointly.values()].flatMap(x=>[...x])),
 excludedJointPositiveAndSingleDivisionTripleCounts:[...jointly].sort((a,b)=>a[0]-b[0]).map(([p,counts])=>({positive:p,singleDivision:[...counts].sort((a,b)=>a-b)})),
 combinedAllEligiblePositions:hold.common+8,
 combinedThreeWayPositiveBounds:range(p.map(x=>h[3]+x.three)),
 combinedAtLeastTwoPositiveBounds:range(p.map(x=>h[2]+h[3]+x.two+x.three)),
 normalizedSpellingConsensusWithinExcludedUnknown:true};
const C646={physicallyIndependentFolioNumbersNotAssumed:true,identifiedHoldoutNames:0,actualNamedEntityTruthObserved:false,
 outsideThreeWayPositivePositions:h[3],priorOutsidePositiveFolioDiagnostic:hold.posthocLeafDiagnostic};
console.log(JSON.stringify({C643,C644,C645,C646,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

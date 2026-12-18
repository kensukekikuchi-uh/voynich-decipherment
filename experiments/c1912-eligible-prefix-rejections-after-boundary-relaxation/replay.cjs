"use strict";
const run = function run(){
 const data=[
  {from:1,positionBound:63467,chapterBound:1801,noisyFalsePosition:850,longE:[991,791],longS:[3835,2100],longM:[15286,4222]},
  {from:2,positionBound:160,chapterBound:96,noisyFalsePosition:4,longE:[9,9],longS:[25,24],longM:[157,148]},
  {from:3,positionBound:0,chapterBound:0,noisyFalsePosition:0,longE:[0,0],longS:[0,0],longM:[0,0]}
 ];
 return {rows:data.map(({from,positionBound,chapterBound,noisyFalsePosition,longE,longS,longM})=>{
 const lower=[positionBound,chapterBound];
 const calc=v=>{const extras=v.map((a,i)=>a-longE[i]);if(extras.some(v=>v<0))throw Error('not nested');if(extras[0]<noisyFalsePosition)throw Error('strict-noise count');const maxRescues=[extras[0]-noisyFalsePosition,extras[1]];return {additionalFalseEdges:extras,maximumRescuesFromOldEligibleKeys:maxRescues,stillEligibleAndRejectedAtLeast:maxRescues.map((x,i)=>Math.max(0,lower[i]-x))};};
 if(longM.some((x,i)=>x<longS[i]))throw Error('not nested');
 return {from,to:from+1,cleanLower:lower,strictNoisyFalsePositionOutsideOldPrefix:noisyFalsePosition,repair:calc(longS),merge:calc(longM)};
 }),jointCleanAndLongRelaxationOnly:true,manuscriptReadingVerified:false};
};
console.log(JSON.stringify(run()));

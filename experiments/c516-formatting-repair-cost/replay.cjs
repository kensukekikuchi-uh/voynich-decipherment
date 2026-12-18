'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["d882408eaf293e941a2ef99f49582a9163a76dacfe261928c73e7604151e41ac","127f958a6af908b9d8d3d0df6923b03b341c395d90dc7c3f9f5da4bffb2eb94e","2bba2b6405b2b5f21f7fa71401179f103b0f10bec5a990747357263f22b2f365","a7df8cbb1c3dbf1c7c5877d4e463493d449b5c1b7153ba1a9c0dc5b6933d5e1c"];
if(process.argv.length!==6)throw Error('usage: provide prior C329 expected/method and C334 expected/method');
const input=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior file changed');return b});
const [x,,y]=input.map((a,i)=>i%2?null:JSON.parse(a.toString('utf8')));
const d=x.c329.summary.reverse.hist, cases=y.c334.cases;
if(x.c329.alignments.reverse!==1||String(Object.keys(d))!=='1,2'||d[1]+d[2]!==cases||
  y.c335.casesWithFit!==0||y.c337.minBoundariesRemoved[1]||y.c337.minBoundariesRemoved[2])throw Error('scope of one-operation proof changed');
const C516C517={
  possibleFixedWordAlignments:x.c329.alignments.reverse,
  unresolvedSlotCases:cases,
  minimalUnitCostHistogramWithCommonBoundaryAndCharacterOperations:d,
  checkedUnitBoundaryOperations:['one paired aligned deletion','one paired aligned same-direction one-character movement'],
  totalCostTwoTiesAndNewCombinedSearchAssessed:false
};
const c=x.c331c332;
const C518={structuralExchangeFamilySize:c.distinct,globalKnownRenamings:c.equivalent[0],otherExchanges:c.nonEquivalent[0],
 allScenariosAtMostTwoWithFixedBoundaries:c.allScenariosAtMostTwo,
 underCompleteBoundaryRemovalAllExchangesSharePerSlotHistogram:{...y.c334.global},
 comparisonInLanguageAssessed:false};
const [z1,z2]=[y.c334.joint[0][1],y.c334.joint[0][2]],s3=y.c337.minBoundariesRemoved[3],s6=y.c337.minBoundariesRemoved[6];
if(z1!==5||z2!==2||s3!==5||s6!==2||y.c337.noExactFit!==8)throw Error('alignment cross-tab changed');
const tables=[];
for(let t=0;t<=Math.min(z2,s3);t++)if(z2-t<=s6)tables.push([s3-t,t,s6-(z2-t),z2-t]);
const bands=[[0,1],[1,6],[1,3],[2,3]].map(([num,den])=>{
 const n=tables.map(row=>row.reduce((s,count,i)=>{
    const B=i<2?3:6,D=i%2+1;return s+(num*B<den*D?count:0);
 },0));
 return {lowerPriceInclusive:[num,den],betterByDeletionAloneCaseBounds:[Math.min(...n),Math.max(...n)]};
});
const C519={fixedWordCostByMinimumExactDeletionTables:tables,cellOrder:['b3_d1','b3_d2','b6_d1','b6_d2'],bands,
 pureDeletionOnly:true,attainmentInActualDocumentNotAssessed:true};
console.log(JSON.stringify({C516C517,C518,C519,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

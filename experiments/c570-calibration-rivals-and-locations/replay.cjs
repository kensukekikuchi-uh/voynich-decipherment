'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: pass prior C339 expected and method');
const a=fs.readFileSync(process.argv[2]), b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='48bdac1249decdc7269d24d015bab60f10f5b5141157d39fa62bf60945cfdbc0'||sha(b)!=='938fc7d9c481be68ec666ab44b5a5c7053c044633b9a604afc4a07406b9e9766')throw Error('unexpected predecessor');
const prior=JSON.parse(a.toString('utf8')),C570={},C571={},C572={},C573={};
for(const n of [2,3]){
 const {clean,noisy,E,N,S,M}=prior[n];
 if(clean!==77||noisy!==77||N.locations[0]||N.locations[1])throw Error('prior known control scope');
 const trueChapter=N.chapters[0]+N.chapters[1];
 C570[n]={queryCount:noisy,queriesWithOnlyWrongLocationCandidates:N.locations[2],queriesWithTrueChapterButNoTrueLocation:trueChapter,
   wrongPositionCount:N.locations[4],wrongChapterCandidateCount:N.chapters[4],
   wrongPositionsWithinTrueChapterBounds:[trueChapter,trueChapter?N.locations[4]-N.chapters[4]:0]};
 C571[n]=Object.fromEntries([['E',E],['S',S],['M',M]].map(([k,r])=>{
   if(r.locations[0]+r.locations[1]!==77||r.locations[0]!==r.chapters[0])throw Error('unique truth projection gate');
   return [k,{uniqueAtEitherResolution:r.locations[0],additionalUniqueFromChapterProjection:0,
    wrongLocations:r.locations[4],wrongChapters:r.chapters[4]}];
 }));
 C572[n]={previouslyWrongOnlyQueriesThatMustRemainAmbiguousAfterRecovery:N.locations[2],previouslyEmpty:N.locations[3],
  amongPreviouslyEmpty:{S:{ambiguous:S.locations[1]-N.locations[2],unique:S.locations[0]},
  M:{ambiguous:M.locations[1]-N.locations[2],unique:M.locations[0]}}};
 C573[n]={additionalWrongLocationCandidatesWhenMReplacesS:M.locations[4]-S.locations[4],additionalTrueLocationHits:0};
}
for(const n of [4,10]){
  const x=prior[n];
  if(x.noisy!==77||x.clean!==77||x.S.locations[0]!==77||x.M.locations[0]!==77)throw Error('not same full chapter set');
}
const C574={lengthSpecificQueryInstances:154,distinctGoldChapterStartPositions:77,
  shorterPassageIsAPrefixAtEachGoldStart:true,
  plantedBoundaryAfterWord:[2,5],reportedLongQueryLengths:[4,10],independentlyNewSourcePositionsPerLengthNotAsserted:true};
console.log(JSON.stringify({C570,C571,C572,C573,C574,knownLatinPlantedErrorCalibration:true,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}));

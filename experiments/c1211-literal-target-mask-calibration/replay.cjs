'use strict';
const x={exactOwn:43,originalCorrect:10,originalAbstain:33,exactOwnAbsent:34,exactOwnAbsentOwnTriComplete:12};
const q='abcde', tri=w=>Array.from({length:Math.max(0,w.length-2)},(_,i)=>w.slice(i,i+3));
function chapters(C){
 const keys=new Map();
 C.forEach((words,j)=>words.forEach(word=>tri(word).forEach(t=>{
  if(!keys.has(t))keys.set(t,new Set()); keys.get(t).add(j);
 })));
 return keys;
}
function only(keys,m=null){
 const ids=new Set();
 for(const chunk of tri(q)){
  const s=keys.get(chunk);if(s?.size!==1)continue;
  const j=s.values().next().value;
  if(m&&!m.get(chunk)?.has(j))continue;
  ids.add(j);
 }
 return ids.size===1?ids.values().next().value:null;
}
function result(C){
 const old=chapters(C), masked=chapters(C.map(c=>c.filter(w=>w!==q)));
 for(const [chunk,ids] of masked)if(![...ids].every(j=>old.get(chunk)?.has(j)))throw Error('non-monotone support');
 const status=o=>o===null?'abstain':o===0?'correct':'wrong';
 return [status(only(old)),status(only(old,masked)),status(only(masked))];
}
const T=[
 result([[q],['xabcy']]), result([[q,'xbcdx'],[q]]), result([[q,'xbcdx'],['xabcy']])
];
if(T.map(row=>row.join()).join(';')!=='correct,abstain,wrong;abstain,abstain,correct;correct,correct,abstain')throw Error('toy counterexamples');
const out={
 C1211:{maskedExactLiteralTokensFromEveryChapter:true,usesCorrectChapterToChooseMask:false,joinsAcrossMask:false},
 C1212:{frozenOriginalUniqueAssignmentsSeparateFromReIndexedAssignments:true,supportedChapterSetsCanOnlyShrink:true,exclusivityCanAppearOrDisappear:true},
 C1213:{syntheticOutputOrder:['original','frozen-after-mask','reindexed-after-mask'],originalCorrectCanNewlyBeWrong:T[0],originalAbstentionCanNewlyBeCorrect:T[1]},
 C1214:{retainedOldCorrectSupportCanConflictWithNewlyUniqueCompetitor:T[2],artificialOnly:true},
 C1215:{historicalMargins:x,frozenMaskedCorrectBoundsAmongOriginalExactOwn:[0,x.originalCorrect],initialAbstentionsStillAbstainInFrozenArm:x.originalAbstain,frozenMaskedWrongAmongExactOwn:0,forOriginalTen:{otherChaptersExactQueryOccurrencePossible:false,reIndexedCorrectUpperBoundGivenS:"s",reIndexedWrongUpperBoundGivenS:"10-s",whenFrozenKept:["correct","abstain"],whenFrozenLost:["wrong","abstain"],actualSObserved:false}},
 C1216:{wrongImpossibleInReindexedExactOwnAbsentButOwnTriComplete:x.exactOwnAbsentOwnTriComplete,otherExactOwnAbsentCountWithoutThatGuarantee:x.exactOwnAbsent-x.exactOwnAbsentOwnTriComplete,historicalMaskedScoresNotObserved:true,manuscriptReadings:0,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');

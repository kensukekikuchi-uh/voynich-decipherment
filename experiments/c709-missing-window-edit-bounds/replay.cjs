'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab","b23646df3a1dcc145bbae876e73f0d3a53804c2b2a2ad2b5d4e14386a478a080"];
if(process.argv.length!==4)throw Error('pass two pinned results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run([labeled,combined]){
const mult=combined.c486AnonymousCountConstraints.jointLengthProfiles.map(x=>x.lengths);
const sum=x=>x.reduce((a,b)=>a+b,0),range=n=>Array.from({length:n},(_,i)=>i),pop=x=>{let s=0;while(x){s+=x&1;x>>=1;}return s;};
const stages=[labeled.c381.joint,labeled.c381.union,labeled.c382.union], stageNames=['joint-full-word','union-full-word','union-visible-run'];
const roleNames=['one','multi'];
function greedy(l,B,T){
 const ints=[];
 for(const [w,m] of [[2,B],[3,T]])for(let j=0;j<=l-w;j++)if(m&(1<<j))ints.push([j,j+w-1]);
 ints.sort((a,b)=>a[1]-b[1]);
 let last=-1,c=0;
 for(const [start,end] of ints)if(last<start){last=end;c++;}
 // Independent brute force within small words.
 let truth=l;
 for(let mask=0;mask<(1<<l);mask++)if(ints.every(([a,b])=>range(b-a+1).some(i=>mask&(1<<(i+a)))))truth=Math.min(truth,pop(mask));
 if(truth!==c)throw Error('interval hitting check');
 return c;
}
const chunks=new Map();
for(let l=3;l<=8;l++){
 const out=[];
 for(let bm=0;bm<1<<(l-1);bm++){
  let force=0;
  for(let j=0;j<l-2;j++)if(bm&(3<<j))force|=1<<j;
  for(let tm=force;tm<1<<(l-2);tm++)if((tm&force)===force){
   const c=greedy(l,bm,tm);
   out.push({bm,tm,a:[Number(!!bm),Number(!!tm),pop(bm),pop(tm)],notes:[c,Number(c>1),Number(c===1)]});
  }
 }
 chunks.set(l,out);
}
const margins=(area,stage)=>[stage[area][1][2],stage[area][2][2],stage[area][1][3],stage[area][2][3]];
function fold(steps,target){
 let states=new Map([['0',Array(target.length+steps[0][0].notes.length).fill(0)]]);
 for(const step of steps){
  const ns=new Map();
  for(const V of states.values())for(const R of step){
   const W=V.map((v,i)=>v+(i<target.length?R.a[i]:R.notes[i-target.length]));
   if(target.some((x,i)=>W[i]>x))continue;
   ns.set(W.join(','),W);
  }
  states=ns;
 }
 return [...states.values()].filter(v=>target.every((x,i)=>x===v[i])).map(v=>v.slice(target.length));
}
function summary(s){
 if(!s.length)throw Error('no compatible mask allocations');
 return s[0].map((_,i)=>[Math.min(...s.map(v=>v[i])),Math.max(...s.map(v=>v[i]))]);
}
const r=roleNames.map((scope,k)=>stageNames.map((stage,i)=>{
 const set=mult.flatMap(t=>fold(t[k].map(l=>chunks.get(l)),margins(scope,stages[i])));
 return {reference:stage,scope,statBounds:summary(set),distinctScoreSummaryEntriesAcrossProfiles:set.length};
}));
const scoped=[];
for(const [k,scope] of roleNames.entries()){
 const targets=stages.map(S=>margins(scope,S)), fullTarget=targets.flat(), agg=[], perProfile=[];
 const loc=new Map();
 function avail(l){
  if(loc.has(l))return loc.get(l);
  const opts=targets.map(T=>chunks.get(l).filter(x=>x.a[0]<=T[0]&&x.a[1]<=T[1]&&(T[0]!==4||x.a[0]===1)&&(T[1]!==4||x.a[1]===1)
   &&x.a[2]<=(x.a[0]?T[2]-T[0]+1:0)&&x.a[3]<=(x.a[1]?T[3]-T[1]+1:0)));
  const dedup=new Map();
  for(const v of opts[2])for(const s of opts[1])if(v.bm===s.bm&& (v.tm&s.tm)===v.tm){
   for(const j of opts[0])if((s.bm&j.bm)===s.bm&&(s.tm&j.tm)===s.tm){
    const z={a:[...j.a,...s.a,...v.a],notes:[j.notes[0],s.notes[0],v.notes[0]]};
    dedup.set([...z.a,...z.notes].join(),z);
   }
  }
  const z=[...dedup.values()];loc.set(l,z);return z;
 }
 for(const t of mult){const a=fold(t[k].map(avail),fullTarget);agg.push(...a);perProfile.push({lengths:t[k],hittingMinimumBoundsByStage:summary(a),hasAllWordSlotsCoverableByAtMostOnePositionInEachNestedPool:a.some(v=>v.every((x,i)=>x===targets[i][1]))});}
 const ranges=summary(agg.map(v=>[v[0]-v[1],v[1]-v[2],v[0]-v[2]]));
 const cost=summary(agg);
 scoped.push({scope,editBoundDropsInOrder:['shared strict to either-edition strict','either-edition strict to visible-run union','shared strict to visible-run union'],ranges,cost,perProfile,scoreSummariesAcrossProfiles:agg.length});
}
const C711={fixedNestedReferenceResults:scoped,exactMasksAndRealTargetsStillUnknown:true};
return {C709:{missingBigramOrTrigramIntervalMustContainAtLeastOneChangedCharacter:true,intervalGreedyVerifiedMaskStates:sum([...chunks.values()].map(a=>a.length)),distanceBoundDoesNotGuaranteeAnyReplacementOrWindowMatches:true},C710:{scoreFields:['sum of each word minimum hitting edits','word slots with hitting minimum at least two','word slots with hitting minimum one'],anonymousSeparateReferenceBounds:r,physicalLetterChangesActuallyScored:0},C711,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));

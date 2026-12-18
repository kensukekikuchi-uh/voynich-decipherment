'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pins=["4b93e5dc5af478f5962181d49e73c2e324005b18d2aab99eaa67cb15a12e2ed0","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1","e73ee63803d4f26748d9937d6090d775a0de2d72d11f627d2b0bfc7eaff27bcb"];
if(process.argv.length!==6)throw new Error('expected four pinned prior scope files');
const inputs=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw new Error('wrong prior input '+i);return b.toString('utf8');});
const profileI=[[1,0,0,0],[0,0,1,1],[0,0,1,0],[0,1,0,0],[0,1,0,1],[0,1,1,0],[0,1,1,1],[2,1,0,1]];
const profileE=[[0,0,0,1],[0,0,1,0],[0,1,1,0],[0,1,1,1],[1,1,0,0],[1,1,0,1],[1,1,1,0],[2,0,0,0]];
function uniq(a){return [...new Set(a)];}
function sum(a){return a.reduce((q,x)=>q+x,0);}
function perms(a){return a.length?a.flatMap((x,i)=>perms(a.filter((_,j)=>j!==i)).map(y=>[x,...y])):[[]];}
function multiplicities(a){return uniq(a).map(x=>a.filter(y=>x===y).length).sort((x,y)=>y-x);}
function countMap(a,b){
 const cnt=w=>new Map(uniq(w).map(x=>[x,w.filter(y=>x===y).length]));
 const A=cnt(a),B=cnt(b);
 return uniq([...A.keys(),...B.keys()]).map(x=>[(A.get(x)||0),(B.get(x)||0)].join(','));
}
function pack(s){return Object.assign({},...s.trim().split('\n').map(JSON.parse));}
function tile(w,units){
 const f=Array(w.length+1).fill(false);f[0]=true;
 for(let i=0;i<w.length;i++)if(f[i])for(const u of units)if(w.startsWith(u,i))f[i+u.length]=true;
 return f[w.length];
}
function training(profiles,miss,units,style){
 const rows=[profiles[0],profiles[0],profiles[0],profiles[1],profiles[1],...profiles.slice(2)];
 const marks=Array(11).fill('');
 const alpha=uniq(units.join('').split('')).sort();
 const ps=perms([1,2,3]).map(p=>[0,...p]);
 const can=p=>rows.map(row=>p.map(i=>row[i]).join(',')).sort().join('|');
 if(ps.filter(p=>can(p)===can([0,1,2,3])).length!==1)throw new Error('toy profile must be rigid');
 if(JSON.stringify(multiplicities(rows.map(x=>x.join(','))))!=='[3,2,1,1,1,1,1,1]')throw new Error('bad training class pattern');
 let w=-1;
 if(style==='i'){
   [marks[0],marks[1],marks[2]]=['h','a','d']; marks[rows.findIndex(r=>r[0]===2)]='s';
 }else{
   [marks[3],marks[4]]=['h','i']; w=rows[3].findIndex(x=>x>0);
   const js=rows.map((r,i)=>r[w]>0&&i!==3&&i!==4?i:-1).filter(i=>i>=0);
   [marks[js[0]],marks[js[1]]]=['s','n'];
 }
 const pool=alpha.filter(x=>x!==miss&&!marks.includes(x));let j=0;
 for(let i=0;i<marks.length;i++)if(!marks[i])marks[i]=pool[j++];
 const words=[0,1,2,3].map(k=>{
   const symbols=rows.flatMap((r,i)=>Array(r[k]).fill(marks[i]));
   const prefix=(style==='i'&&k===0)?['s','h','s']:(style==='e'&&k===w)?['s','h','i','n']:[];
   for(const x of prefix){const j=symbols.indexOf(x);if(j<0)throw new Error('toy prefix missing');symbols.splice(j,1);}
   return [...prefix,...symbols].join('');
 });
 return words;
}
function tileCount(w,units){
 const ways=Array(w.length+1).fill(0);ways[0]=1;
 for(let i=0;i<w.length;i++)if(ways[i])for(const u of units)if(w.startsWith(u,i))ways[i+u.length]+=ways[i];
 return ways.at(-1);
}
function toy(trainStyle,hold,u,expected){
 let first=training(trainStyle==='i'?profileI:profileE,trainStyle,u,trainStyle);
 if(expected.forceFailureAtFirstTrainingWord){
   first=trainingOnlyAReverseFailure(u);
 }
 const W=[...first,...hold], out=hold.join('').split('').filter(x=>!first.join('').includes(x));
 const c=(a,b)=>multiplicities(countMap(a.split(''),b.split('')));
 const raw=style=>{
    const h=JSON.stringify(hold.map(s=>multiplicities(s.split(''))));
    if(style===9)return h==='[[1,1,1],[2,1,1,1,1],[2,1,1],[1,1,1,1]]';
    return h==='[[1,1,1],[1,1,1,1],[2,1,1],[2,1,1,1,1]]';
 };
 if(sum(hold.map(x=>x.length))!==17||out.join('')!==trainStyle.repeat(4)||!hold.slice(0,2).join('').includes(trainStyle)||!hold.slice(2).join('').includes(trainStyle)||!raw(hold[0].length+hold[1].length)||uniq(first.join('')).length!==11)throw new Error('toy exposure/shape mismatch');
 const two=c(hold[0],hold[1]),other=c(hold[2],hold[3]);
 const f=n=>n<=1?1:n*f(n-1);
 if(two.reduce((a,x)=>a*f(x),1)!==144||other.reduce((a,x)=>a*f(x),1)!==6)throw new Error('toy factor mismatch');
 const V=W.map(x=>tileCount(x,u)),R=W.map(x=>tileCount([...x].reverse().join(''),u));
 if(V.some(x=>!x))throw new Error('toy denied forward');
 const rawResult={forwardTilingCount:V.reduce((a,b)=>a*b,1),ambiguousForwardWordCount:V.filter(x=>x>1).length,reverseFailedTrainingWords:R.slice(0,4).filter(n=>n===0).length,reverseFailedHeldWords:R.slice(4).filter(n=>n===0).length};
 if(JSON.stringify(rawResult)!==JSON.stringify(Object.fromEntries(Object.entries(expected).filter(([k])=>k!=='forceFailureAtFirstTrainingWord'))))throw new Error('toy result mismatch '+JSON.stringify(rawResult));
 return rawResult;
}
function trainingOnlyAReverseFailure(u){
  const rs=[profileI[0],profileI[0],profileI[0],profileI[1],profileI[1],...profileI.slice(2)];
  const table=Array(11).fill('');
  [table[0],table[1],table[2]]=['h','i','s'];table[rs.findIndex(r=>r[0]===2)]='n';
  const available=uniq(u.join('').split('')).sort().filter(c=>c!=='e'&&!table.includes(c));let J=0;
  for(let i=0;i<table.length;i++)if(!table[i])table[i]=available[J++];
  return [0,1,2,3].map(w=>w===0?'shinn':rs.flatMap((t,i)=>Array(t[w]).fill(table[i])).join(''));
}
function verify(method,shapePrior,phrasePrior,directionPrior){
 const match=method.match(/const us=(\[[^\n]+\]);/);
 if(!match)throw new Error('unit list not found');
 const u=JSON.parse(match[1]),p=pack(shapePrior),q=pack(phrasePrior),z=pack(directionPrior);
 if(u.length!==14||u.filter(x=>x.length>1).sort().join(',')!=='ee,iin,in,sh'||q.C865.totalInactiveOccurrences!==4||q.C865.withinWordPairOverlapCounts.high.join(',')!=='0'||z.C876.ifEveryWordTilesInAtLeastOneDirection.newDistinctCount!==1||!z.C877.ifAllTrainingBidirectionalAndAllWordsForward.newIsI)throw new Error('wrong archived premises');
 const h=p.C752.multiWordComponentLengthAndRepetitionStructure.map(x=>x.pattern);
 if(h.filter(x=>x.includes(2)).length!==2||[...h,...p.C751.singleWordShapesInFrozenRelativeOrder].filter(x=>x.includes(2)).length!==3)throw new Error('wrong shape counts');
 const all=toy('e',['mor','eendky','eeny','ndkm'],u,{forwardTilingCount:4,ambiguousForwardWordCount:2,reverseFailedTrainingWords:1,reverseFailedHeldWords:0});
 const H9=toy('i',['mor','iindky','iiny','ndkm'],u,{forwardTilingCount:1,ambiguousForwardWordCount:0,reverseFailedTrainingWords:0,reverseFailedHeldWords:2});
 const H7=toy('i',['ind','akmo','inee','iinrsy'],u,{forwardTilingCount:2,ambiguousForwardWordCount:1,reverseFailedTrainingWords:0,reverseFailedHeldWords:3});
 const H7Alt=toy('i',['ind','akmo','nine','iinrsy'],u,{forwardTilingCount:1,ambiguousForwardWordCount:0,reverseFailedTrainingWords:0,reverseFailedHeldWords:2});
 const A=toy('e',['mor','eendky','eeny','ndkm'],u,{forwardTilingCount:4,ambiguousForwardWordCount:2,reverseFailedTrainingWords:1,reverseFailedHeldWords:0,forceFailureAtFirstTrainingWord:true});
 const H7Four=toy('i',['ind','shak','inee','iinrsy'],u,{forwardTilingCount:2,ambiguousForwardWordCount:1,reverseFailedTrainingWords:0,reverseFailedHeldWords:4});
 if(tileCount(trainingOnlyAReverseFailure(u)[0].split('').reverse().join(''),u)!==0)throw new Error('first slot direction witness wrong');
 return [
  {C880:{conditionalMaxAmbiguousWordSlots:2,conditionalMaxProductOfTileCountsAtFixedOrientations:4,anonymousSharpExample:all,actualAllLabelTilingKnown:false}},
  {C881:{ifTrainingReversibleAndAllForward:{high9:{lowOverlap:1,conditionalProduct:1,example:H9},high7:{lowOverlap:2,conditionalMaxProduct:2,maxExample:H7,oneProductExample:H7Alt}},actualHighLengthKnown:false}},
  {C882:{ifTrainingReversibleAllForwardAndTwoExactTilingsInTheHigh7Branch:{minimumHeldReverseFailures:3,anonymousSharpExample:H7},actualWordDirectionsOrValuesKnown:false}},
  {C883:{conditionalOneTotalReverseFailureRequiresNewSingleton:true,conditionalOneTotalReverseFailureMustBeInTraining:true,firstTrainingSlotFailureExample:A,oneBTrainingSlotFailureExample:all,anyActualFailureKnown:false}},
  {C884:{ifTrainingReversibleAllForwardAndTwoExactTilingsInTheHigh7Branch:{possibleNumberOfReverseFailedHeldWords:[3,4],bothAnonymousWitnesses:[H7,H7Four]},anyActualFailureKnown:false}}
 ];
}

for(const x of verify(...inputs)) console.log(JSON.stringify(x));

'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const pins=["01a76d6c7886bc83083bb936cc8bc7d0437b5617238aeea104d516b64e50a486","ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c","e34be1bc407582b592b4d7ef7ab6512fd64e274dfb2454ce737e80cc48251fe8","593b81da53bdce62ee531032e4e15191811088a8dda0dafadea88c9cf611687b","abf72f823962ef437c9e91d0683f5144c7ee8cb50fccaee97b871e633e1ff849","a97e0fe3cc19130881865eb8a10df5cac918c29cb0c88fb345de46cca24b74b3","96d81be86d7b27217e3dd8d512e71fe9a824d0465f71c37884f3ffa4e21b6fb9","c6066ccfb98d42a216ea4b16b8f444dc3b09ee67dd207d6bc6915e4e1efb76d4","3f356639d6255e9217a07e7246e2cef461ee76c6a367f2b415687c5a37d12712","5433cc5813243235b921e23b167a87fb8384ec06fc64e9c5d9265e8ae87c29b1"];
if(process.argv.length!==pins.length+2)throw Error('usage: pass README and expected pairs for five evidence-gate predecessors');
for(const [i,filename] of process.argv.slice(2).entries())if(sha(fs.readFileSync(filename))!==pins[i])throw Error('prior exact archived evidence changed');
const pop=x=>x.toString(2).replace(/0/g,'').length, sum=a=>a.reduce((s,x)=>s+x,0);
function weight(rows,n){
 return Array.from({length:n},(_,i)=>Math.min(rows.filter(r=>r[0]===i&&r[2]===0).length,rows.filter(r=>r[0]===i&&r[2]===1).length));
}
function brute(rows,F,G,s){
 let row=Infinity,block=Infinity;
 for(let split=0;split<(1<<F);split++)if(pop(split)<=s){
   for(let assignment=0;assignment<(1<<F);assignment++){
     let wrong=0,groups=0;
     for(const [i,g,e] of rows)if((split&(1<<i))===0&&((assignment>>i)&1)!==e){wrong++;groups|=1<<g}
     row=Math.min(row,wrong);block=Math.min(block,pop(groups));
   }
 }
 return {row,block};
}
function cover(rows,F,G){
 const E=[];
 for(let i=0;i<F;i++){
   const a=rows.filter(x=>x[0]===i&&x[2]===0),b=rows.filter(x=>x[0]===i&&x[2]===1);
   for(const x of a)for(const y of b)E.push((1<<x[1])|(1<<y[1]));
 }
 let best=G;
 for(let S=0;S<(1<<G);S++)if(E.every(q=>q&S))best=Math.min(best,pop(S));
 return best;
}
let state=0x93f23;
function random(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state>>>8)%n}
let frozenFamiliesChecked=0,blockDistancesChecked=0,splitBudgetsChecked=0;
for(let t=0;t<700;t++){
 const F=1+random(5),G=1+random(6),R=1+random(18), rows=Array.from({length:R},()=>[random(F),random(G),random(2)]);
 const w=weight(rows,F).sort((a,b)=>b-a),base=brute(rows,F,G,0);
 if(base.row!==sum(w))throw Error('row distance formula failed');
 if(base.block!==cover(rows,F,G))throw Error('block cover theorem failed');
 frozenFamiliesChecked++;blockDistancesChecked++;
 for(let s=0;s<=F;s++){const z=brute(rows,F,G,s);splitBudgetsChecked++;
   if(z.row!==sum(w.slice(s)))throw Error('postselection distance failed');
 }
}
const C511={artificialFrozenFamilyCases:frozenFamiliesChecked,rowDistance:'sum of per-family smaller edge/nonedge counts',requiresFrozenBinarySites:true};
const C512={artificialBlockDistanceCases:blockDistancesChecked,blockDistance:'vertex cover, including forced loops',bothHypothesesAllowOneArbitraryBlockErrorMinDistance:3,knownOneBlockErasureMinDistance:2};
const C513={reviewedArchivePackages:["c239-line-structure","c368-figure-marker-continuity","c416-character-spans-and-cuts","c426-reciprocal-positional-transfer","c433-matched-editorial-roles"],
    qualifiesForPhysicallyReflowedSameContentPair:[false,false,false,false,false],
    appliesOnlyToArchivedScope:true,liveEvidenceSearched:false};
const sameGroup=Array.from({length:20},(_,j)=>[0,0,+ (j>=10)]);
const splitExample=[[5,0],[4,0],[1,1]].flatMap(([w,g],i)=>Array.from({length:2*w},(_,j)=>[i,g,+ (j>=w)]));
const splitTop=splitExample.filter(r=>r[0]!==0),splitLow=splitExample.filter(r=>r[0]!==2);
const C514={syntheticSplitBudgetChecks:splitBudgetsChecked,
  illustrationTenRowsOfSeparationInOneGroup:brute(sameGroup,1,1,0),
  splittingLargestFamilyBlockDistance:cover(splitTop,3,2),splittingSmallestFamilyBlockDistance:cover(splitLow,3,2),
  sortingFormulaForBlocksNotAsserted:true};
function fixture(D,kind){
 if(kind==='loops') return {groups:D,rows:Array.from({length:D},(_,g)=>[[g,g,0],[g,g,1]]).flat()};
 if(kind==='clique'){
   const groupCount=D+1,rows=[];let family=0;
   for(let g=0;g<groupCount;g++)for(let h=g+1;h<groupCount;h++){rows.push([family,g,0],[family,h,1]);family++;}
   return {groups:groupCount,rows};
 }
 return {groups:2*D,rows:Array.from({length:D},(_,i)=>[[i,i,0],[i,D+i,1]]).flat()};
}
const C515={modes:['loops permitted','loops excluded','each group has one fixed edge status'],
 tests:[2,3].map(D=>({targetBlockDistance:D,cases:['loops','clique','matching'].map(mode=>{
  const f=fixture(D,mode), count=Math.max(...f.rows.map(r=>r[0]))+1, b=brute(f.rows,count,f.groups,0);
  if(b.block!==D||cover(f.rows,count,f.groups)!==D)throw Error('artifact fixture');
  return {type:mode,groups:f.groups,families:count,measuredBlockDistance:b.block};
 })}))};
console.log(JSON.stringify({C511,C512,C513,C514,C515,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

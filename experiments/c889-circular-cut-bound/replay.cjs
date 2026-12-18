'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pins=["4b93e5dc5af478f5962181d49e73c2e324005b18d2aab99eaa67cb15a12e2ed0","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1","12a717bd4e6cdcea24b185acdd40b688e72b09ab945a37c3e30b1221643effbc"];
if(process.argv.length!==5)throw new Error('expected three pinned prior files');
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
function rotations(w){return uniq(Array.from({length:w.length},(_,i)=>w.slice(i)+w.slice(0,i)));}
function cyc(w,u){return rotations(w).some(s=>tile(s,u));}
function both(w,u,f){return f(w,u)&&f(w.split('').reverse().join(''),u);}
function minCost(w,u,f){
 let best=Infinity;
 for(let mask=1;mask<1<<w.length;mask++){
   const s=[...w].filter((_,i)=>mask>>i&1).join('');
   if(both(s,u,f))best=Math.min(best,w.length-s.length);
 }
 return best;
}
function score(train,held,u,goal){
 const out=held.join('').split('').filter(c=>!train.join('').includes(c));
 const f=n=>n<=1?1:n*f(n-1);
 const p=(s,t)=>multiplicities(countMap(s.split(''),t.split(''))).reduce((a,n)=>a*f(n),1);
 const hi=held[0].length+held[1].length;
 if(held.length!==4||held.join('').length!==17||p(held[0],held[1])!==144||p(held[2],held[3])!==6||out.length!==4||!held.slice(0,2).join('').split('').some(x=>!train.join('').includes(x))||!held.slice(2).join('').split('').some(x=>!train.join('').includes(x)))throw new Error('toy profile mismatch');
 const a=held.map(w=>minCost(w,u,tile)),b=held.map(w=>minCost(w,u,cyc));
 const v={toyUnseenDistinct:uniq(out).length,highLength:hi,originalHeldAllLinearForward:held.every(x=>tile(x,u)),minLinear:sum(a),minWithRotations:sum(b),deletedPerHeldWordWithRotations:b};
 if(v.toyUnseenDistinct!==goal[0]||v.highLength!==goal[1]||v.minLinear!==goal[2]||v.minWithRotations!==goal[3])throw new Error('distance mismatch '+JSON.stringify(v));
 return v;
}
function replacementWitness(train,base,repair,u,wantU,wantS){
  const diff=[...base.join('')].filter((c,i)=>c!==repair.join('')[i]).length;
  const unseen=base.join('').split('').filter(c=>!train.join('').includes(c));
  const size=uniq(unseen).length;
  const shape=w=>JSON.stringify(multiplicities([...w]));
  const f=n=>n<=1?1:n*f(n-1);
  const prod=(a,b)=>multiplicities(countMap([...a],[...b])).reduce((v,n)=>v*f(n),1);
  const baseHi=base[0].length+base[1].length;
  if(diff!==wantS||size!==wantU||unseen.length!==4||base.join('').length!==17||!base.slice(0,2).join('').split('').some(x=>!train.join('').includes(x))||!base.slice(2).join('').split('').some(x=>!train.join('').includes(x))||!repair.every((w,i)=>w.length===base[i].length&&both(w,u,tile))||
    prod(base[0],base[1])!==144||prod(base[2],base[3])!==6||
    JSON.stringify(base.map(shape).sort())!==JSON.stringify([[1,1,1],[1,1,1,1],[2,1,1],[2,1,1,1,1]].map(JSON.stringify).sort()))throw new Error('substitution example invalid');
  return {unseenTypes:size,highLength:baseHi,minimumReplacementsUnderAnonymousMargins:diff,originalAllForward:base.every(s=>tile(s,u))};
}
function verify(method,c862,c885){
 const m=method.match(/const us=(\[[^\n]+\]);/);if(!m)throw new Error('unit list missing');
 const u=JSON.parse(m[1]),k=pack(c862),c=pack(c885);
 if(u.length!==14||u.filter(s=>s.length>1).sort().join(',')!=='ee,iin,in,sh'||k.C865.totalInactiveOccurrences!==4||!k.C865.bothPhrasesWithAtLeastOneInactiveOccurrence||String(k.C865.withinWordPairOverlapCounts.high)!=='0'||c.C885.minimumDeletionOccurrencesByDistinctUnseen.map(a=>a[1]).join(',')!=='3,2,2,3')throw new Error('archive scope mismatch');
 const t=training(profileI,'i',u,'i');
 if(!t.every(w=>both(w,u,tile))||uniq(t.join('')).length!==11)throw new Error('toy training not reversible');
 if(both('iin',u,tile)||!both('iin',u,cyc)||!both('in',u,cyc)||both('aain',u,cyc))throw new Error('rotation exception mismatch');
 const examples=[
  [['ind','akmo','iine','ninrsy'],[1,7,3,2]],
  [['mor','nindky','iinz','naeo'],[2,9,3,1]],
  [['qmo','zdkr','nine','ninasy'],[3,7,2,2]],
  [['qmo','nindkr','eeza','awky'],[4,9,3,3]]
 ];
 const v=examples.map(([w,g])=>score(t,w,u,g)),H9=score(t,['mor','iindky','iiny','ndkm'],u,[1,9,4,3]);
 const replacements=[
  replacementWitness(t,['ind','akmo','nine','iinrsy'],['end','akmo','nine','ninrsy'],u,1,2),
  replacementWitness(t,['mor','nindky','ziin','naeo'],['mor','nindky','niin','naeo'],u,2,1),
  replacementWitness(t,['qmo','zdkr','nine','ninasy'],['emo','adkr','nine','ninasy'],u,3,2),
  replacementWitness(t,['qmo','nindkr','eeza','awky'],['emo','nindkr','eeea','aeky'],u,4,3)
 ];
 const repl9=replacementWitness(t,['mor','iindky','iiny','ndkm'],['mor','nindky','niny','ndkm'],u,1,2);
 return [
   {C889:{stillImpossibleForEveryOriginalWordToTileBothOrientationsEvenWithCircularCuts:true,shortCircularExceptionValidated:[2,3],actualRotationsOrDirectionsKnown:false}},
   {C890:{minAcrossAnonymousMarginCasesByOriginalDistinctUnseen:v.map(o=>[o.toyUnseenDistinct,o.minWithRotations]),linearReferenceLowerBounds:[3,2,2,3],fixedRetainedSequenceBeforeIndependentCircumferentialCuts:true,anyHistoricDeletionKnown:false}},
   {C891:{anonymousWitnesses:v,actualRetainedWordsNotObserved:true}},
   {C892:{ifUniqueOriginalUnseenType:{high7MinimumAcrossAnonymousMarginCases:2,high9MinimumAcrossAnonymousMarginCases:3},bothCanAlreadyTileEntireOriginalSetForwardInArtificialWitnesses:v[0].originalHeldAllLinearForward&&H9.originalHeldAllLinearForward,high9Witness:H9,actualPhraseLengthOrDeletionKnown:false}},
   {C893:{linearFixedLengthReplacementMinimaByOriginalDistinctUnseen:replacements.map(r=>[r.unseenTypes,r.minimumReplacementsUnderAnonymousMargins]),anonymousWitnesses:replacements,ifUniqueUnseenHigh9Example:repl9,actualReplacementSitesOrValuesKnown:false}}
 ];
}

for(const line of verify(...inputs))console.log(JSON.stringify(line));

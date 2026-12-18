'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pins=["4b93e5dc5af478f5962181d49e73c2e324005b18d2aab99eaa67cb15a12e2ed0","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1","030eb1d87aab71363709961cec37c04534df490362f6e474d293234f9b9337a4"];
if(process.argv.length!==5)throw new Error('expected three pinned metadata/aggregate files');
const inputs=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw new Error('wrong prior file '+i);return b.toString('utf8');});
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
function reverseTiles(w,u){return tile(w,u)&&tile([...w].reverse().join(''),u);}
function withAliases(w,alias){return [...w].map(x=>alias[x]??x).join('');}
function verify(m,prior,repairs){
 const q=m.match(/const us=(\[[^\n]+\]);/);if(!q)throw new Error('unit list absent');
 const u=JSON.parse(q[1]),P=pack(prior), R=pack(repairs);
 const rawAlphabet=uniq(u.join('')), single=u.filter(w=>w.length===1);
 if(rawAlphabet.length!==12||single.length!==10||P.C865.totalInactiveOccurrences!==4||!P.C865.bothPhrasesWithAtLeastOneInactiveOccurrence||String(P.C865.withinWordPairOverlapCounts.high)!=='0'||!R.C889.stillImpossibleForEveryOriginalWordToTileBothOrientationsEvenWithCircularCuts)throw new Error('bad archived premises');
 const train=training(profileI,'i',u,'i');
 if(uniq(train.join('')).length!==11||!train.every(w=>reverseTiles(w,u)))throw new Error('toy train scope mismatch');
 const examples=[
  {held:['mor','iindky','iiny','ndkm'],alias:{i:'e'}},
  {held:['mor','nindky','ziin','naeo'],alias:{z:'n'}},
  {held:['qmo','zdkr','nine','ninasy'],alias:{q:'e',z:'a'}},
  {held:['qmo','nindkr','eeza','awky'],alias:{q:'e',z:'e',w:'e'}}
 ];
 const fact=n=>n<=1?1:n*fact(n-1);
 const shape=(a,b)=>multiplicities(countMap([...a],[...b])).reduce((v,n)=>v*fact(n),1);
 const v=examples.map(({held,alias},i)=>{
   const all=[...train,...held], source=uniq(all.join(''));
   const unseen=held.join('').split('').filter(x=>!train.join('').includes(x));
   if(unseen.length!==4||uniq(unseen).length!==i+1||!held.slice(0,2).join('').split('').some(x=>unseen.includes(x))||!held.slice(2).join('').split('').some(x=>unseen.includes(x))||
     shape(held[0],held[1])!==144||shape(held[2],held[3])!==6||
     JSON.stringify(held.map(w=>multiplicities(w.split(''))).sort())!==JSON.stringify([[1,1,1],[1,1,1,1],[2,1,1],[2,1,1,1,1]].sort()))throw new Error('bad alias example');
   const W=all.map(w=>withAliases(w,alias));
   if(!W.every(w=>reverseTiles(w,u))||!train.every(w=>withAliases(w,alias)===w))throw new Error('bad alias rule');
   const im=uniq(W.join(''));
   const diff=source.length-im.length;
   if(diff!==[1,1,2,3][i])throw new Error('rank deficit mismatch');
   return {sourceUnseenTypes:i+1,sourceAlphabetSize:source.length,outputAlphabetSize:im.length,rankDeficit:diff,toyChangedOccurrences:all.join('').split('').filter((v,i)=>v!==W.join('')[i]).length};
 });
 const base=[...train,...examples[0].held];
 const tested=uniq(train.join('')).map(a=>({single:single.includes(a),works:base.map(w=>withAliases(w,{i:a})).every(w=>reverseTiles(w,u))}));
 if(tested.some(t=>t.single!==t.works)||tested.filter(x=>x.works).length!==10)throw new Error('alias target mismatch');
 return [
   {C894:{minimumRankLossByOriginalUnseenCount:v.map(x=>[x.sourceUnseenTypes,x.rankDeficit]),independentSyntheticWitnesses:v,fixedAliasesBeforeTiling:true,actualAliasOrReadingKnown:false}},
   {C895:{forOneUnseenTypeWithTrainingIdentitiesFixed:{allowedAliasTargetsAreSingletonCapable:true,syntheticTrainedTargetsTested:tested.length,syntheticTargetsWorking:tested.filter(x=>x.works).length},actualAliasIdentityKnown:false}}
 ];
}

for(const x of verify(...inputs))console.log(JSON.stringify(x));

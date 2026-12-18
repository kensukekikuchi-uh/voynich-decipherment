'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["4b93e5dc5af478f5962181d49e73c2e324005b18d2aab99eaa67cb15a12e2ed0","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1","1fe4b622bde86789f5fb0a39b4f10f29160a056a7c53ef84b151b38b4e8dbce8"];
if(process.argv.length!==6)throw new Error('expected four pinned static prior files');
const inputs=process.argv.slice(2).map((x,i)=>{
 const b=fs.readFileSync(x);
 if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw new Error('wrong prior file '+i);
 return b.toString('utf8');
});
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
function checkedWitness(u,style,wantedNew,shape){
 const train=training(style==='i'?profileI:profileE,style,u,style);
 const held=['mor','iindky','iiny','ndkm'];
 const W=style==='i'?[...train,...held]:[...train,...held.map(s=>s.replaceAll('i','e'))].map(w=>[...w].map(x=>x===wantedNew?'e':x==='e'?wantedNew:x).join(''));
 const t=W.slice(0,4),H=W.slice(4),forms=t.map(w=>multiplicities(w.split('')));
 if(JSON.stringify(forms)!==JSON.stringify(shape))throw new Error('toy assembly shape mismatch');
 const outside=H.join('').split('').filter(a=>!t.join('').includes(a));
 if(outside.length!==4||uniq(outside).length!==1||outside[0]!==wantedNew||!H.slice(0,2).join('').includes(wantedNew)||!H.slice(2).join('').includes(wantedNew)||uniq(t.join('')).length!==11)throw new Error('toy exposure mismatch');
 const facts=[countMap(H[0].split(''),H[1].split('')),countMap(H[2].split(''),H[3].split(''))].map(multiplicities);
 if(JSON.stringify(facts)!=='[[4,3,1],[3,1,1,1]]')throw new Error('toy phrase profile mismatch');
 if(uniq(H[0]).some(x=>H[1].includes(x))||uniq(H[2]).filter(x=>H[3].includes(x)).length!==1)throw new Error('toy overlap mismatch');
 const forward=W.map(x=>tile(x,u)),reverse=W.map(x=>tile(x.split('').reverse().join(''),u));
 if(forward.some(x=>!x)||reverse.filter(x=>!x).length!==(style==='i'?2:1))throw new Error('toy parsing mismatch');
 return {syntheticForwardAccepted:forward.filter(Boolean).length,syntheticReverseAcceptedByScope:[reverse.slice(0,4).filter(Boolean).length,reverse.slice(4).filter(Boolean).length],syntheticUnseenOccurrences:outside.length};
}
function verify(method,prior,held,slot){
 const m=method.match(/const us=(\[[^\n]+\]);/);if(!m)throw new Error('fixed inventory not found');
 const unit=JSON.parse(m[1]), alphabet=uniq(unit.join(''));
 const onlyH=unit.filter(s=>s.includes('h')),onlyI=unit.filter(s=>s.includes('i'));
 const single=unit.filter(s=>s.length===1);
 if(unit.length!==14||unit.filter(s=>s.length>1).sort().join(',')!=='ee,iin,in,sh'||onlyH.join(',')!=='sh'||onlyI.sort().join(',')!=='iin,in'||single.length!==10||alphabet.length!==12)throw new Error('inventory properties changed');
 const P=pack(prior),H=pack(held),S=pack(slot);
 if(P.C750.sameCanonicalHistoricalRecordProjection!==true||P.C750.earlierCohortAuditKeepsSameSixSharedNumberAndSpellingPairsUnderTheComparedNormalizations!==true)throw new Error('cohort not proved');
 const shape=P.C751.singleWordShapesInFrozenRelativeOrder,hold=P.C752.multiWordComponentLengthAndRepetitionStructure.map(r=>r.pattern);
 if(hold.length!==4||hold.filter(r=>r.includes(2)).length!==2||[...shape,...hold].some(r=>r.filter(x=>x>1).length>1)||H.C865.totalInactiveOccurrences!==4||!H.C865.bothPhrasesWithAtLeastOneInactiveOccurrence||H.C865.withinWordPairOverlapCounts.high.join(',')!=='0'||S.C872.countsConditionedOnClassPresenceInA['1,0'].count!==6)throw new Error('archived premises do not fit');
 const I=checkedWitness(unit,'i','i',shape);
 const others=single.filter(s=>s!=='s'&&s!=='n').map(x=>checkedWitness(unit,'e',x,shape));
 return [
  {C875:{fixedWritingUnits:unit.length,singleCharacterUnits:single.length,letterInventory:alphabet.length,trainingDistinct:11,heldWordsWithADoubledType:hold.filter(r=>r.includes(2)).length,unseenOccurrencesInHeld:H.C865.totalInactiveOccurrences,bothDirectionsForAllEightWordsPossible:false,actualPerWordCoverage:null}},
  {C876:{ifEveryWordTilesInAtLeastOneDirection:{newDistinctCount:1,cannotBeNew:['h','s','n'],trainingMustContain:['h','s','n']},actualNewIdentity:null}},
  {C877:{ifAllTrainingBidirectionalAndAllWordsForward:{newIsI:true,atLeastOneReverseFailureInEachHeldPhrase:true},artificialWitness:I}},
  {C878:{atLeastOneReverseFailureGivenAllForwardUnderAnonymousMargins:true,artificialMinimumAttained:1,singletonAlternativeExample:others[0]}},
  {C879:{possibleNovelIdentitiesByArtificialWitnessCounts:{restricted:I?1:0,singleCharacterAlternatives:others.length},sameAnonymousMarginsDoNotRejectAllForward:true,anyActualWordTiled:null}}
 ];
}

for(const x of verify(...inputs))console.log(JSON.stringify(x));

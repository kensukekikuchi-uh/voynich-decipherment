'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pins=["4b93e5dc5af478f5962181d49e73c2e324005b18d2aab99eaa67cb15a12e2ed0","dc2d4f53bf0f050c1adce6eb1eee4e55ba8f6521e1e827f80f9c636734cc08e1","e73ee63803d4f26748d9937d6090d775a0de2d72d11f627d2b0bfc7eaff27bcb"];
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
function repairMin(w,u){
 let min=Infinity;
 for(let mask=1;mask<1<<w.length;mask++){
   const v=[...w].filter((_,i)=>mask>>i&1).join('');
   if(tile(v,u)&&tile([...v].reverse().join(''),u))min=Math.min(min,w.length-v.length);
 }
 return min;
}
function assess(train,held,u,target){
 if(!train.every(w=>tile(w,u)&&tile([...w].reverse().join(''),u)))throw new Error('training not exactly reversible');
 const types=uniq(train.join(''));
 if(types.length!==11)throw new Error('training scope');
 const out=held.join('').split('').filter(x=>!types.includes(x));
 if(out.length!==4||!held.slice(0,2).join('').split('').some(x=>!types.includes(x))||!held.slice(2).join('').split('').some(x=>!types.includes(x)))throw new Error('toy novel occurrence invariant');
 const f=n=>n<=1?1:n*f(n-1);
 const F=i=>multiplicities(countMap(held[i].split(''),held[i+1].split(''))).reduce((a,n)=>a*f(n),1);
 if(F(0)!==144||F(2)!==6||sum(held.map(x=>x.length))!==17||held.filter(z=>multiplicities(z.split('')).includes(2)).length!==2||held.some(z=>multiplicities(z.split('')).some(c=>c>2)))throw new Error('bad toy profiles');
 const d=held.map(s=>repairMin(s,u)), n=uniq(out).length, got={unseenTypes:n,minimumDeletedOccurrences:sum(d),minimumChangedWords:d.filter(x=>x>0).length,originalHeldAllForward:held.every(s=>tile(s,u)),highLength:held[0].length+held[1].length};
 if(JSON.stringify(got)!==JSON.stringify(target))throw new Error('wrong repaired witness '+JSON.stringify(got));
 return got;
}
function verify(method,known,unitsOld){
 const m=method.match(/const us=(\[[^\n]+\]);/);if(!m)throw new Error('unit list missing');
 const u=JSON.parse(m[1]),k=pack(known),o=pack(unitsOld);
 if(u.length!==14||uniq(u.join('')).length!==12||k.C865.totalInactiveOccurrences!==4||!k.C865.bothPhrasesWithAtLeastOneInactiveOccurrence||String(k.C865.withinWordPairOverlapCounts.high)!=='0'||!o.C877.ifAllTrainingBidirectionalAndAllWordsForward.newIsI)throw new Error('prior premise mismatch');
 const train=training(profileI,'i',u,'i');
 const cases=[
   [['ind','akmo','nine','iinrsy'],{unseenTypes:1,minimumDeletedOccurrences:3,minimumChangedWords:2,originalHeldAllForward:true,highLength:7}],
   [['zmo','adky','ninz','ninkrs'],{unseenTypes:2,minimumDeletedOccurrences:2,minimumChangedWords:2,originalHeldAllForward:false,highLength:7}],
   [['qmo','zdkr','nine','ninasy'],{unseenTypes:3,minimumDeletedOccurrences:2,minimumChangedWords:2,originalHeldAllForward:false,highLength:7}],
   [['qmo','nindkr','eeza','awky'],{unseenTypes:4,minimumDeletedOccurrences:3,minimumChangedWords:3,originalHeldAllForward:false,highLength:9}]
 ];
 const wit=cases.map(([held,r])=>assess(train,held,u,r));
 const H9=assess(train,['mor','iindky','iiny','ndkm'],u,{unseenTypes:1,minimumDeletedOccurrences:4,minimumChangedWords:2,originalHeldAllForward:true,highLength:9});
 return [
   {C885:{minimumDeletionOccurrencesByDistinctUnseen:[1,2,3,4].map((symbolTypes,i)=>[symbolTypes,[3,2,2,3][i]]),conditionalOnExactReversibleTrainingAndMatchingRetainedWordForBothOrientations:true,actualDeletionsMeasured:false}},
   {C886:{anonymousAttainmentExamples:wit,combinedOriginalMarginsNotManuscriptStrings:true}},
   {C887:{ifTrainingReversibleAndAllOriginalWordsForward:{high7MinimumAcrossAnonymousMarginCases:3,high9MinimumAcrossAnonymousMarginCases:4,high9AnonymousExample:H9},actualHighPhraseLengthOrDeletionKnown:false}},
   {C888:{whenExactlyOneUnseenTypeAtLeastTwoHeldWordsMustChange:true,sharpTwoWordChangeExample:wit[0],actualWordChangeKnown:false}}
 ];
}

for(const x of verify(...inputs))console.log(JSON.stringify(x));

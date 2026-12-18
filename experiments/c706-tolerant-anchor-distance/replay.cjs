'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866","4590e6d85780ddb4aba346cdb7dca92efd183d45e1fdc525e69f8e3667791bb0"];
if(process.argv.length!==4)throw Error('pass two pinned results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run([base,staged]){
const g=base.c402.nontrivialGroups;
if(base.c402.active!==11||g.join()!=='2,3'||base.c402.conditionalKeys!=='12'||staged.C578.allF68MinimumTwoTypeSets!==1||staged.C578.actualSeparatingWordTypesIdentified)throw Error('wrong conditional archive scope');
const range=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((a,b)=>a+b,0);
function* perms(n,palette,p=[]){
 if(n===p.length){yield p;return}
 for(const b of palette)if(!p.includes(b))yield*perms(n,palette,[...p,b]);
}
const keys=spare=>[...perms(2,[0,1])].flatMap(a=>[...perms(3,range(3+spare).map(x=>x+2))].map(b=>[...a,...b]));
const dist=(a,b)=>sum(a.map((v,i)=>Math.max(0,v-b[i])));
const bmap=(X,f,m)=>X.map(v=>range(m).map(y=>f.includes(y)?v[f.indexOf(y)]:0));
function midpoint(a,b,e){
 let c=[...a],n=dist(a,b),u=Math.min(e,n);
 for(let i=0;i<u;i++){
  const p=c.findIndex((v,i)=>v>b[i]), q=c.findIndex((v,i)=>v<b[i]);
  if(p<0||q<0)throw Error('unfinished midpoint');
  c[p]--;c[q]++;
 }
 if(dist(a,c)>e||dist(b,c)>e)throw Error('not midpoint');return c;
}
let seed=3331201;const rand=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>16)%n;
const C706={failureOfDiscriminationWithTwoKeys:'at most 2e in every word or no more than s+2b far word slots before any known losses',classFixedPairWitnessThreshold:'absolute count difference greater than 2e',unknownWholeWordAndKnownErasureThreshold:'at least s+2b+1 distinct far slots per allowed symbol transposition',usesExactInitialAnchorsAndFullClassPermutations:true};
const C707={whenSomeClassHasFreeTargetValuesAlsoRequire:'same far-slot threshold for each source character against zero in that class',forFixedImageClassesNoSourceCharacterPresenceTestAdded:true};
let fixtures=0,allPairs=0,constructedAmbiguous=0,farChecked=0,nearChecked=0;
for(let rep=0;rep<192;rep++){
 const spare=rep%2,e=rep%3,s=rand(3),b=rand(3),width=1+rand(6),X=range(width).map(()=>range(5).map(()=>rand(6)));
 const K=keys(spare).map(f=>bmap(X,f,5+spare)),pCount=[],zCount=[];
 for(const A of [[0,1],[2,3,4]])for(const a of A)for(const c of A)if(a<c)pCount.push(X.filter(row=>Math.abs(row[a]-row[c])>2*e).length);
 if(spare)for(const a of [2,3,4])zCount.push(X.filter(row=>row[a]>2*e).length);
 let lowest=width+1,best;
 for(let a=0;a<K.length;a++)for(let c=a+1;c<K.length;c++){
  const d=range(width).filter(i=>dist(K[a][i],K[c][i])>2*e);
  if(d.length<lowest){lowest=d.length;best=[a,c,d];}allPairs++;
 }
 if(lowest!==Math.min(...pCount,...zCount))throw Error('candidate key minimum mismatch');
 if(lowest<=s+2*b){
  const [a,c,d]=best,erased=new Set(d.slice(0,s)),remaining=d.filter(i=>!erased.has(i)),bad=new Set(remaining.slice(0,b)),far=new Set(remaining);
  const output=range(width).map(i=>erased.has(i)?null:far.has(i)?(bad.has(i)?K[a][i]:K[c][i]):midpoint(K[a][i],K[c][i],e));
  const failed=key=>output.filter((w,i)=>w&&dist(w,key[i])>e).length;
  if(failed(K[a])>b||failed(K[c])>b)throw Error('invalid shared observation');
  nearChecked+=output.filter((w,i)=>w&&!far.has(i)).length;
  farChecked+=remaining.length;constructedAmbiguous++;
 }
 fixtures++;
}
C707.syntheticExamples={fixtures,allPairs,constructedAmbiguous,farChecked,nearChecked};
let minA=99,minB=99,minBoth=99,robustCounts=new Set();
const alpha=[];
for(let a=0;a<=12;a++)for(let b=0;b<=12-a;b++)if(Math.abs(a-b)>2){minA=Math.min(minA,a+b);alpha.push(a+b);}
for(let c=0;c<=12;c++)for(let d=0;d<=12-c;d++)for(let f=0;f<=12-c-d;f++){
 const count=[Math.abs(c-d),Math.abs(c-f),Math.abs(d-f)].filter(q=>q>2).length;
 robustCounts.add(count);
 if(count===3){minB=Math.min(minB,c+d+f);for(const av of alpha)minBoth=Math.min(minBoth,av+c+d+f);}
}
if(minA!==3||minB!==9||minBoth!==12||!robustCounts.has(1))throw Error('wrong length minima');
const C708={conditionalTwoClassSizes:g,f68OnlyOldExactTwoWordPlan:['A-only','B-all-three'],onlyPossibleRobustTwoWordPlanIsTheSameExactPlan:true,unknownOneWithinWordSubstitutionThreshold:3,minCharactersInBClassToSeparateAllThreePairs:9,minCharactersInAClassToSeparateItsPair:3,minCombinedActiveClassCharactersAcrossTheTwoWords:12,extraActualLengthAndCountGapReports:0,robustPairMasksCanHaveExactlyOneBTrait:true,actualRobustnessUnscored:true};
return {C706,C707,C708,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));

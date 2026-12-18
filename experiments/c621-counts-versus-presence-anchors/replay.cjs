'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866","44e9321746a4611cdfc864d4906f0295ad293701dc78ac836e64ecfe663fd224","26549fa7b6c58d73d6841f70a4852ad48009b7e5cd1c1bdbef85fbec05113f92","1519fe9e2920884a326d8fb7dffdd4471c7c26b7d37c1129fe1e748d021ce4ea","4590e6d85780ddb4aba346cdb7dca92efd183d45e1fdc525e69f8e3667791bb0","c2eb7bc62d41809bcbeb4a7db2b39a358f342f13c7786b9a12806fbe07e68f64"];
if(process.argv.length!==8)throw Error('pass C402–403, C405, and C575–578 archive output/method pairs');
const x=process.argv.slice(2).map((q,i)=>{const b=fs.readFileSync(q);if(sha(b)!==pins[i])throw Error('wrong archival witness');return b.toString('utf8')});
const f=JSON.parse(x[0]), a=JSON.parse(x[2]), old=JSON.parse(x[4]), panel=a.panels;
const sum=x=>x.reduce((p,q)=>p+q,0), sort=x=>x.slice().sort((a,b)=>a-b), same=(a,b)=>String(a)===String(b);
const bits=[1,2,4,8], B=[2,4,8], two=[6,10,12], A=1;
const masks=[0,1,6,7,10,11,12,13,14,15], support=(rows)=>bits.map(b=>rows.filter(m=>m&b).length);
const posMem=f.c402.combined.exposedDistinctTypes;
if(posMem!==20||f.c402.combined.distinguishingTypes!==9||f.c402.combined.minimum!==3||
   !same(f.c403.combined.support,[1,2,7,7])||!same(f.c402.nontrivialGroups,[2,3])||
   !same(Object.values(panel).map(x=>x.knownActiveTypes),[3,5,0])||
   !same(panel.f68r1.pairSupport,[0,0,3,3])||!same(panel.f68r2.pairSupport,[1,2,3,4])||
   a.mergedFullyExposed!==27||!same(a.mergedPairSupport,[2,4,12,13])||a.threshold1.sets!=='2')
 throw Error('different f75/f68 comparison');
function* combinations(n,start=0,x=[]){if(!n){yield x;return}for(let i=start;i<masks.length;i++)yield* combinations(n-1,i,[...x,masks[i]])}
function pairCover(xs){let n=0;for(let i=0;i<xs.length;i++)for(let j=i+1;j<xs.length;j++)if((xs[i]|xs[j])===15)n++;return n}
function min(xs){let best=Infinity;
 for(let S=1;S<(1<<xs.length);S++){let mask=0,n=0;
  for(let i=0;i<xs.length;i++)if((1<<i)&S){mask|=xs[i];n++}
  if(mask===15)best=Math.min(best,n);
 }
 return best;
}
function compactMin(xs){
 const Y=[...new Set(xs)].filter(Boolean), best=min(Y);
 return Number.isFinite(best)?best:null;
}
const field=[[0,1],[2,3],[2,4],[3,4]], profiles={};
for(let n=0;n<(4**5);n++){
 let m=n, v=[];
 for(let i=0;i<5;i++){v.push(m%4);m=Math.floor(m/4)}
 const code=w=>field.reduce((a,[i,j],k)=>a+(w[i]!==w[j]?bits[k]:0),0);
 const exact=code(v), pres=code(v.map(x=>+(x>0)));
 if(pres&~exact||(pres&14)===14)throw Error('presence unrealistically distinguishes more');
 const row=profiles[exact]??={binaryModes:new Set(),allPositive:false};
 row.binaryModes.add(pres);if(v.every(x=>x>0))row.allPositive=true;
}
let states=0, compact3=0, overlap5=0;
for(const weak of B){
 const X=[0,0,0,0,0,0,0,0,0,0,0,A,...two.flatMap(m=>Array(m&weak?1:6).fill(m))];
 for(const r1 of two)for(const r2 of combinations(5)){
  if(!same(sort(support(r2)),panel.f68r2.pairSupport))continue;
  const Y=[r1,r1,r1,...r2];
  for(const sh of new Set(Y)){
   if(!two.includes(sh))continue;
   const i=Y.indexOf(sh), Z=[...X,...Y.filter((_,j)=>i!==j)];
   if(!same(sort(support(Z)),a.mergedPairSupport)||Z.includes(15)||pairCover(Z)!==2)continue;
   states++;
   const sf=X.map(m=>m===14?0:m), ss=Y.map(m=>m===14?0:m);
   if([...X,...Y].some(m=>!profiles[m].binaryModes.has(m===14?0:m)||!profiles[m].allPositive))throw Error('an abstract projection failed');
   if(compactMin(sf)!==3||compactMin(ss)!==3||compactMin(r2.map(m=>m===14?0:m))!==3)throw Error('archive mask bounds fail');
   compact3++;
   if(two.some(x=>x!==sh&&sf.includes(x))&&two.some(x=>x!==sh&&ss.includes(x))&&sf.includes(sh)&&ss.includes(sh))overlap5++;
  }
 }
}
if(states!==old.C578.anonymousCompatibleConfigurations||states!==compact3||states!==overlap5)throw Error('changed archived structural family');
const C621={assumesRetainedExactInitialBags:true,activeMapsRemaining:12,
 oneCountTypeSupportsAInEachFolio:true,
 losingABinarySeparationWouldMakeThatFolioIncapableOfIdentifyingTheMap:true,
 feasibleActualBinarySupportUnknown:true,syntheticCountProfilesTested:4**5};
const C622={minimumPresenceOnlyAnswersIfPossibleInEachFolio:3,r2AloneCanBeThreeOnlyInFavorableAbstractProjection:true,
 minimumFolioSpecificAnswerSlotsForEitherKnownWholeFolioLossIfPossible:6};
const C623={differentLiteralTypesRequiredAtLeast:5,sharedTypeCouldAllowFiveInAnAbstractProjection:true,
 allPositiveCountsCouldAlsoMakePresenceUninformative:true,
 anonymousCountTablesForWhichBothProjectionsWork:states};
const C624={f68OriginalMinimumPairRequiresExactB3ToKeepTwoSlots:true,
 exactAOnlyCanBecomePresenceIfItsPairHasDifferentPresence:true,actualMultiplicityAvailabilityUnknown:true};
console.log(JSON.stringify({C621,C622,C623,C624,exactAnswersObserved:false,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

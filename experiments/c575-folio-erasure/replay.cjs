'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866","44e9321746a4611cdfc864d4906f0295ad293701dc78ac836e64ecfe663fd224","26549fa7b6c58d73d6841f70a4852ad48009b7e5cd1c1bdbef85fbec05113f92","1519fe9e2920884a326d8fb7dffdd4471c7c26b7d37c1129fe1e748d021ce4ea"];
if(process.argv.length!==6)throw Error('usage: pass prior C402 and C405 expected/method pairs');
const v=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior package mismatch');return b});
const [a,,b]=v.map((x,i)=>i%2?null:JSON.parse(x.toString('utf8')));
const source=s=>s.slice(s.indexOf('(function matchedFourSource'),s.indexOf('(function selectEntries')).replace(/\nconst (entry|select)=$/,'');
const entry=s=>s.slice(s.indexOf('(function selectEntries')).split('return held});')[0];
const m1=v[1].toString('utf8'),m2=v[3].toString('utf8');
if(source(m1)!==source(m2)||entry(m1)!==entry(m2))throw Error('historical f75 selector differs');
const F=a.c402.combined, fsupport=a.c403.combined.support, pp=Object.values(b.panels),
  q=b.mergedPairSupport, sum=s=>s.reduce((x,y)=>x+y,0), sort=s=>s.slice().sort((x,y)=>x-y);
function same(a,b){return String(a)===String(b)}
if(!same(a.c402.nontrivialGroups,[2,3])||a.c402.conditionalKeys!=='12'||
   !same([F.exposedDistinctTypes,F.distinguishingTypes,F.minimum],[20,9,3])||
   !same(fsupport,[1,2,7,7])||!same(pp.map(x=>x.knownActiveTypes),[3,5,0])||
   !same(pp[0].pairSupport,[0,0,3,3])||!same(pp[1].pairSupport,[1,2,3,4])||
   !same(pp[2].pairSupport,[0,0,0,0])||sum(pp.map(x=>x.wordTypes))!==b.allPanelTypes||
   b.threshold1.minimum!==2||b.threshold1.sets!=='2'||!same(q,[2,4,12,13]))
   throw Error('different frozen inventory');
const shared=F.exposedDistinctTypes+sum(pp.map(x=>x.knownActiveTypes))-b.mergedFullyExposed,
  weight=sum(fsupport)+sum(pp.flatMap(x=>x.pairSupport))-sum(q);
if(shared!==1||weight!==2)throw Error('alternate overlap model');
const A=1, B=[2,4,8], TWO=[6,10,12], all=15;
const domains=[0,A,...TWO,...TWO.map(x=>x|A),14,15];
const support=rows=>[A,...B].map(x=>rows.filter(y=>x&y).length);
function pairs(rows){let o=[];for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++)if((rows[i]|rows[j])===all)o.push([i,j]);return o}
function* combinations(n,start=0,p=[]){if(n===0){yield p;return}for(let i=start;i<domains.length;i++)yield* combinations(n-1,i,[...p,domains[i]])}
let states=0;
for(const low of B){
  // f75 min 3 implies no full B mask and no A+2B mask, hence 1 A and 8 two-B masks.
  const X=[...Array(11).fill(0),A,...TWO.flatMap(x=>Array(x&low?1:6).fill(x))];
  if(!same(sort(support(X)),fsupport)||pairs(X).length||X.includes(all))throw Error('f75 deductions');
  for(const r1 of TWO)for(const r2 of combinations(5)){
    if(!same(sort(support(r2)),pp[1].pairSupport))continue;
    const Y=[r1,r1,r1,...r2];
    for(const cross of new Set(Y)){
      if(!TWO.includes(cross))continue;
      const j=Y.indexOf(cross), Z=[...X,...Y.slice(0,j),...Y.slice(j+1)];
      if(!same(sort(support(Z)),q)||pairs(Z).length!==2||Z.includes(all))continue;
      states++;
      const yp=pairs(Y),rp=pairs(r2);
      if(rp.length!==1||yp.length!==1||rp[0].some(i=>r2[i]===cross)||
         !same(sort(rp[0].map(i=>r2[i])),[1,14])||Math.min(...support(Y))!==1)
         throw Error('archive margins do not force the stronger conclusions');
    }
  }
}
if(!states)throw Error('no feasible anonymous integer configuration');
const C575={fixedInitialBagsCondition:true,firstFolioExtraBagMinimum:F.minimum,
 secondFolioExtraBagMinimum:2,secondFolioPanelSufficing:'f68r2',
 folioSpecificAnswerSlotsRequiredToTolerateEitherKnownWholeFolioLoss:F.minimum+2,
 distinctLiteralTypesAlsoRequired:F.minimum+2};
const C576={additionalFolioBlocks:2,minFolioBlockDistance:2,canTolerateAnyOneKnownFolioErasure:true,
 canCorrectOneUnknownEntireFolioError:false,initialBagTruthAvailabilityAssumed:true};
const C577={firstFolioMinimumDistinctTypeDistance:fsupport[0],secondFolioMinimumDistinctTypeDistance:1,
 cannotTolerateArbitraryOneFolioLossAndOneFurtherTypeErasure:true,smallestFullUnionDistinctTypeSupport:q[0],
 cannotGuaranteeCorrectionOfOneArbitraryExtraTypeErrorPerFolio:true};
const C578={r2MinimumTwoTypeSets:1,allF68MinimumTwoTypeSets:1,
 fullUnionMinimumTwoTypeSets:Number(b.threshold1.sets),distinctEligibleTypeSharedBetweenFolios:shared,
 sharedTypeInUniqueF68MinimumSet:false,anonymousCompatibleConfigurations:states,actualSeparatingWordTypesIdentified:false};
console.log(JSON.stringify({C575,C576,C577,C578,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));

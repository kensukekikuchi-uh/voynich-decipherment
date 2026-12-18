'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
const total=x=>x.reduce((a,b)=>a+b,0);
function read(file,pin){
 const b=fs.readFileSync(file);
 if(crypto.createHash('sha256').update(b).digest('hex')!==pin)throw Error('prior SHA mismatch');
 return String(b).trim().split('\n').map(JSON.parse);
}
if(process.argv.length!==7)throw Error('five anonymous predecessor snapshots required');
const ordinal=read(process.argv[2],'ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c');
const [earlier]=read(process.argv[3],'5a30591ce007cb4af33dd574fd083408a74d3a7e11747f74973cb016fc76bf09');
const [stars]=read(process.argv[4],'31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057');
const [shape]=read(process.argv[5],'579eb74a455a62917ca869f511738945c121bdb1bdfc2d9e6b43fb19013ba930');
const [control]=read(process.argv[6],'2e5edd3bb1823034249b7231f8099500448393520cdd2227fb50c74180b74d3d');
const firstN=(n,base=0)=>Array.from({length:n},(_,i)=>base+i);
function leftOnly(rights,lefts){
 const r=new Set(rights.flat());return new Set(lefts.flat().filter(a=>!r.has(a))).size;
}
function putOpposite(L,R){
 const group=(max,a,b,base)=>[firstN(max,base),firstN(a,base),firstN(b,base+Math.min(a,max-b))];
 const outL=[firstN(L[0]),...group(R[0],L[1],L[2],L[0]).slice(1)],
       outR=[firstN(R[0],L[0]),...group(L[0],R[1],R[2],0).slice(1)];
 if(outL.some((a,i)=>a.length!==L[i]||a.some(t=>outR[i].includes(t)))||outR.some((a,i)=>a.length!==R[i]))
   throw Error('synthetic placement');
 return [outL,outR];
}
const C803={},C807={};
for(const [ed,q] of ordinal){
 const cells=[],rows=[];
 for(const [k,parity] of ['odd','even'].entries()){
   const byGap=q.ordinal.map(row=>row[k+1]);
   const L=byGap.map(a=>a[1]),R=byGap.map(a=>a[2]);
   for(let i=0;i<3;i++){
     const w=earlier.C510.cellsByGap[i+1].find(e=>e.ed===ed&&e.lowerQuireParity===parity);
     if(!w||w.opportunities!==byGap[i][0]||w.left!==L[i]||w.right!==R[i])throw Error('direction aggregate mismatch');
   }
   const lowL=L.map((x,i)=>Math.max(0,x-(total(R)-R[i]))),
         lowR=R.map((x,i)=>Math.max(0,x-(total(L)-L[i])));
   if(L.slice(1).some(x=>x>R[0])||R.slice(1).some(x=>x>L[0]))throw Error('opposite construction requires sufficient first gap hits');
   const [a,b]=putOpposite(L,R);
   if(leftOnly(b,a)!==Math.max(...lowL)||leftOnly(a,b)!==Math.max(...lowR)||
      new Set([...a.flat(),...b.flat()]).size!==L[0]+R[0])throw Error('opposite gap fixture');
   cells.push({parity,minimumSuccessExclusiveToOneDirectionAmongAllThreeGaps:{left:Math.max(...lowL),right:Math.max(...lowR)},
     lowerBoundBySpecificGapForExclusiveLeft:lowL,lowerBoundBySpecificGapForExclusiveRight:lowR,
     laterGapAdditionalExactHitCountCanBeZeroInAbstractAddressModel:true});
   const N=q.onset[k].raw[0],F=Math.max(...byGap.map(a=>a[4])),P=total(byGap.map(a=>a[3])),U=N-F;
   // All predictors require >=5 tokens at both endpoints; construction of
   // the earlier onset training cohort gives all clean >=4-word rows by parity.
   // The first >=4-word row of each participating face cannot be a lower row.
   rows.push({parity,cleanRowsWithAtLeastFourWords:N,gapSpecificContributingLowerRowUses:P,
     contributingFacesAtLeast:F,unconditionalMultipleGapLowerRowsInParityAtLeast:Math.max(0,Math.ceil((P-N)/2)),
     multipleGapLowerRowsInParityAtLeastIfParityStableWithinFace:Math.max(0,Math.ceil((P-U)/2))});
 }
 C803[ed]={cells,
  lowerBoundsSummedOverDisjointQuireParities:{
   left:total(cells.map(a=>a.minimumSuccessExclusiveToOneDirectionAmongAllThreeGaps.left)),
   right:total(cells.map(a=>a.minimumSuccessExclusiveToOneDirectionAmongAllThreeGaps.right))
  }};
 const n=total(rows.map(x=>x.cleanRowsWithAtLeastFourWords)),p=total(rows.map(x=>x.gapSpecificContributingLowerRowUses)),maxFace=Math.max(...q.ordinal.map(a=>a[0][4]));
 C807[ed]={cells:rows,allQuireParities:{cleanRowsWithAtLeastFourWords:n,gapSpecificContributingLowerRowUses:p,contributingFacesAtLeast:maxFace,
   distinctContributingLowerRowsUpper:n-maxFace,distinctRepeatedLowerRowsAtLeast:Math.max(0,Math.ceil((p-(n-maxFace))/2))},
   stableFaceParityConditionalStratifiedRepeatedLowerRowsAtLeast:total(rows.map(x=>x.multipleGapLowerRowsInParityAtLeastIfParityStableWithinFace))};
}
if(!same(stars.located,{H:[1,0],U:[1,0],V:[1,1]})||stars.targetVariantForms!==2||stars.differentByOneAtEnd!==2)
 throw Error('two same-prefix star editorial patterns');
const T=shape.c300.target;
if(!same(T.H.permutations,[60,60])||!same(T.U.permutations,[60,60])||!same(T.V.permutations,[120,120]))
 throw Error('repeat shapes gate');
const twoControls=Object.values(shape.c302.out).reduce((s,r)=>s+r.hist[3],0);
if(twoControls!==2||control.C498.anonymousControls['111']!==twoControls||!same(control.C500.orderingsAdmittedAtTarget,[T.H.permutations,T.U.permutations,T.V.permutations]))throw Error('comparison target count');
const C804={presentedStarsScope:'same group-label position in H/U/V',
 HAndUAnonymousShape:[2,1,1,1],VAnonymousShape:[1,1,1,1,1],
 sameFourLeadingPositionsAndOnlyVTerminalDiffers:true,
 exactSharedTargetImpossibleWithSeparateInjectiveCharacterMaps:true,
 allowingWithinWordReorderingDoesNotRemoveObstruction:true,
 otherThreeWitnessCoveragePositiveControlPositions:twoControls,
 controlFivePositionEqualityPartitionsNotReported:true,
 oneCommonDeterministicMapRequiresCollisionOfTheTwoArchivedTerminals:true,
 exactlyOneCollisionSufficesForAnAnonymousFourTypeRepeatTarget:true,
 forAnyFixedTargetContainingTheRequiredRepetitionMinimumAlphabetMergesIsFiveMinusDistinctTargetTypeCount:true,
 arbitraryDeterministicMapsStillCannotProduceAllDistinctTargetFromHOrU:true};
function allParts(n){
 const out=[];
 function step(a){
  if(a.length===n){out.push(a);return;}
  for(let i=0;i<=Math.max(-1,...a)+1;i++)step([...a,i]);
 }
 step([]);return out;
}
function groups(a){
 return Array.from({length:Math.max(...a)+1},(_,v)=>a.map((x,i)=>x===v?i:-1).filter(i=>i>=0));
}
function matching(s,t){
 function rec(i,used){
  if(i===s.length)return 0;
  let ret=rec(i+1,used);
  for(let j=0;j<t.length;j++)if(!(used&(1<<j))){
   const w=s[i].filter(x=>t[j].includes(x)).length;
   ret=Math.max(ret,w+rec(i+1,used|(1<<j)));
  }
  return ret;
 }
 return rec(0,0);
}
const eqSource=groups([0,1,2,3,0]),allDistinct=groups([0,1,2,3,4]);
const profiles={};
for(const p of allParts(5)){
 const target=groups(p),k=target.length,
  i=p[0],j=p[4],formula=i===j?k+1:target[i].length===1&&target[j].length===1?k-1:k;
 if(matching(eqSource,target)!==formula||matching(allDistinct,target)!==k)
   throw Error('exact assignment on five slots');
 const ec=2*(5-formula)+(5-k);
 profiles[k]??={};
 profiles[k][ec]=(profiles[k][ec]??0)+1;
}
const C806={anonymousTargetPartitions:total(Object.values(profiles).flatMap(x=>Object.values(x))),
 totalNecessaryWitnessCopiesCharacterSubstitutionsByDistinctTargetLetters:profiles,
 minimumSubstitutionsOverAllRepeatedTargetPartitions:1,leastForAllDistinctTarget:2,
 repeatedWitnessCopiesAreNotIndependentPhysicalErrors:true,namedTargetValuesNotDetermined:true};
for(const x of [{C803},{C804},{C806},{C807,originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0}])
 console.log(JSON.stringify(x));
